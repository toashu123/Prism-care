
import sys

def check_file(path):
    try:
        with open(path, 'rb') as f:
            content = f.read()
            print(f"File size: {len(content)}")
            print(f"First 10 bytes: {list(content[:10])}")
            
            # Check for BOM
            if content.startswith(b'\xef\xbb\xbf'):
                print("UTF-8 BOM detected!")
            elif content.startswith(b'\xff\xfe'):
                print("UTF-16 LE BOM detected!")
            
            # Check for backticks in the first 100 bytes (imports usually there)
            if b'`' in content[:100]:
                print("Backtick found in first 100 bytes!")
                
    except Exception as e:
        print(f"Error: {e}")

check_file(r'a:\Final_Year_Project\Project\frontend\src\components\UploadReport.jsx')
