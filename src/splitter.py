import pandas as pd
import os
import json
import sys

def main():
    excel_file = sys.argv[1]
    parallel_jobs = int(sys.argv[2])
    
    if not os.path.exists(excel_file):
        raise FileNotFoundError(f'File not found: {excel_file}. Please upload it to the repository first.')
    
    if excel_file.endswith('.csv'):
        df = pd.read_csv(excel_file, dtype=str)
    else:
        df = pd.read_excel(excel_file, dtype=str)
    
    num_col = next((col for col in df.columns if str(col).strip().lower() == 'number'), None)
    if not num_col:
        raise ValueError('Column "Number" not found in the file.')
    
    numbers = df[num_col].dropna().astype(str).str.strip().tolist()
    numbers = [n for n in numbers if n]
    
    total = len(numbers)
    chunk_size = max(1, (total + parallel_jobs - 1) // parallel_jobs)
    
    os.makedirs('./chunks', exist_ok=True)
    
    chunk_ids = []
    for i in range(parallel_jobs):
        start = i * chunk_size
        end = min(start + chunk_size, total)
        if start >= total:
            break
        chunk_df = pd.DataFrame({'Number': numbers[start:end]})
        chunk_df.to_excel(f'./chunks/chunk_{i}.xlsx', index=False)
        chunk_ids.append(i)
    
    github_output = os.environ.get('GITHUB_OUTPUT')
    if github_output:
        matrix_json = json.dumps(chunk_ids)
        with open(github_output, 'a') as f:
            f.write(f'matrix={matrix_json}\n')
    
    print(f'Created {len(chunk_ids)} chunks from {total} numbers.')

if __name__ == '__main__':
    main()
