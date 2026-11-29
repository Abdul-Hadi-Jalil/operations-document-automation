import os
import re
import sys
import pickle
import io

# Windows consoles default to cp1252, which can't encode the emoji used below.
# Force UTF-8 so print() doesn't crash with UnicodeEncodeError.
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# If modifying these scopes, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

def authenticate_drive():
    """Authenticate and return the Drive service object."""
    creds = None
    
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'C:\\Users\\Dotlabs\\Desktop\\company\\documents\\client_secret_115612925093-u7fct56smij859pnph948f3munhuq1jm.apps.googleusercontent.com.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    return build('drive', 'v3', credentials=creds)

def list_all_folders(service, parent_id):
    """List all folders inside a parent folder and print them."""
    query = f"'{parent_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = service.files().list(
        q=query,
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    folders = results.get('files', [])
    
    print(f"\n{'='*50}")
    print(f"Found {len(folders)} folders in parent {parent_id}:")
    print(f"{'='*50}")
    for i, folder in enumerate(folders, 1):
        print(f"{i}. Name: '{folder['name']}' (ID: {folder['id']})")
    print(f"{'='*50}\n")
    
    return folders

def get_folder_id(service, parent_id, folder_name):
    """Get folder ID by name and parent ID."""
    query = f"'{parent_id}' in parents and name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = service.files().list(
        q=query,
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    files = results.get('files', [])

    if not files:
        raise Exception(f"Folder '{folder_name}' not found in parent {parent_id}")
    
    return files[0]['id']

def list_subfolders(service, parent_id):
    """List all subfolders in a parent folder."""
    query = f"'{parent_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = service.files().list(
        q=query,
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    return results.get('files', [])

def find_excel_with_studio_use(service, folder_id):
    """Find Excel file with 'Studio use' in name within a folder."""
    query = f"'{folder_id}' in parents and (mimeType='application/vnd.ms-excel' or mimeType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet') and trashed=false"
    results = service.files().list(
        q=query,
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    files = results.get('files', [])
    
    for file in files:
        if "studio use" in file['name'].lower():
            return file

    return None

def download_file(service, file_id, destination_path):
    """Download a file from Google Drive by its ID."""
    try:
        file_metadata = service.files().get(
            fileId=file_id, fields='name', supportsAllDrives=True
        ).execute()
        file_name = file_metadata.get('name', 'downloaded_file')

        # Strip characters that are illegal in Windows file names (e.g. the '/'
        # in "8/25"), otherwise they'd be treated as path separators.
        file_name = re.sub(r'[\\/:*?"<>|]', '-', file_name)

        if os.path.isdir(destination_path):
            destination_path = os.path.join(destination_path, file_name)

        request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
        fh = io.FileIO(destination_path, 'wb')
        downloader = MediaIoBaseDownload(fh, request)
        
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"Download {int(status.progress() * 100)}% complete.")
        
        print(f"File downloaded successfully: {destination_path}")
        return destination_path
        
    except Exception as e:
        print(f"An error occurred while downloading: {e}")
        return None

def main():
    # Base folder ID from your link
    BASE_FOLDER_ID = '0AD0Q1p-HxpAmUk9PVA'
    
    # Get user input for regex pattern
    user_pattern = input("Enter regex pattern to match folder name: ")
    
    # Authenticate
    print("Authenticating...")
    service = authenticate_drive()
    
    try:
        # STEP 1: List all folders in the base folder
        print("\n📁 Listing all folders in the base drive...")
        all_folders = list_all_folders(service, BASE_FOLDER_ID)
        
        # STEP 2: Try to find 'migrations' folder (case-insensitive)
        print("\n🔍 Looking for 'migrations' folder...")
        migrations_id = None
        migrations_name = None
        
        for folder in all_folders:
            if folder['name'].lower() == 'migrations':
                migrations_id = folder['id']
                migrations_name = folder['name']
                print(f"✅ Found 'migrations' folder: '{migrations_name}' (ID: {migrations_id})")
                break
        
        if not migrations_id:
            print("❌ No folder named 'migrations' found. Please check the folder names above.")
            return
        
        # STEP 3: List all subfolders inside 'migrations'
        print("\n📁 Listing all subfolders inside 'migrations'...")
        subfolders = list_subfolders(service, migrations_id)
        print(f"\n{'='*50}")
        print(f"Found {len(subfolders)} subfolders in 'migrations':")
        print(f"{'='*50}")
        for i, folder in enumerate(subfolders, 1):
            print(f"{i}. Name: '{folder['name']}' (ID: {folder['id']})")
        print(f"{'='*50}\n")
        
        # STEP 4: Match folder name with regex
        pattern = re.compile(user_pattern)
        matched_folder = None
        
        for folder in subfolders:
            if pattern.search(folder['name']):
                matched_folder = folder
                break
        
        if not matched_folder:
            print(f"❌ No folder matched pattern: {user_pattern}")
            return
        
        print(f"✅ Matched folder: '{matched_folder['name']}' (ID: {matched_folder['id']})")
        
        # STEP 5: Find Excel file with 'Studio use' in name
        print("\n🔍 Looking for Excel file with 'Studio use'...")
        excel_file = find_excel_with_studio_use(service, matched_folder['id'])
        
        if not excel_file:
            print("❌ No Excel file with 'Studio use' found in the matched folder.")
            return
        
        print(f"✅ Found Excel file: '{excel_file['name']}' (ID: {excel_file['id']})")
        
        # STEP 6: Download the file
        print("\n📥 Downloading file...")
        download_path = './downloaded_files/'
        os.makedirs(download_path, exist_ok=True)
        
        download_file(service, excel_file['id'], download_path)
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    main()