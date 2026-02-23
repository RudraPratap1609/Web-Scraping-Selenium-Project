import pandas as pd
import asyncio
import aiohttp
from google.colab import drive
from tqdm.auto import tqdm

drive.mount('/content/drive')

OPENROUTER_API_KEY = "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"

file_path = '/content/drive/MyDrive/100k_real_prompts_dataset.csv'
df = pd.read_csv(file_path)

prompts = df['Prompt'].astype(str).tolist()

batch_prompts = prompts[:50000]

MODEL = "openai/gpt-5.2-pro" 
CONCURRENT_REQUESTS = 50 
OUTPUT_FILE = '/content/drive/MyDrive/100k_responses_part1.csv'

async def fetch_response(session, prompt, semaphore, index):
    async with semaphore:
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 150 
        }
        
        try:
            async with session.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    result_text = data['choices'][0]['message']['content']
                    return {"ID": index, "Response": result_text}
                elif response.status == 429:
                    return {"ID": index, "Response": "Error 429: Rate limited. Concurrency too high."}
                else:
                    error_text = await response.text()
                    return {"ID": index, "Response": f"Error {response.status}: {error_text}"}
        except Exception as e:
            return {"ID": index, "Response": f"Exception: {str(e)}"}

async def main():
    semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)
    results = []
    
    timeout = aiohttp.ClientTimeout(total=60) 
    
    async with aiohttp.ClientSession(timeout=timeout) as session:
        tasks = [
            fetch_response(session, prompt, semaphore, i) 
            for i, prompt in enumerate(batch_prompts)
        ]
        
        print(f"Firing off {len(tasks)} requests to OpenRouter...")
        
        for coro in tqdm(asyncio.as_completed(tasks), total=len(tasks)):
            res = await coro
            results.append(res)
            
    print(f"\nSaving {len(results)} responses to {OUTPUT_FILE}...")
    df_results = pd.DataFrame(results)
    df_results.to_csv(OUTPUT_FILE, index=False)
    print("Batch 1 complete!")

await main()