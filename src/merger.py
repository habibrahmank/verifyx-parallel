import pandas as pd
import glob

def main():
    files = glob.glob('./results/*.xlsx')
    if not files:
        raise FileNotFoundError('No result files found')
    
    dfs = [pd.read_excel(f) for f in files]
    final_df = pd.concat(dfs, ignore_index=True)
    final_df.to_excel('VerifyX_Final_Result.xlsx', index=False)
    print(f'Successfully merged {len(final_df)} records.')

if __name__ == '__main__':
    main()
