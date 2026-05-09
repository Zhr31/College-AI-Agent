import os
import io
import pickle
import mimetypes
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

class DriveService:
    SCOPES = ['https://www.googleapis.com/auth/drive.file']

    def __init__(self):
        # Use paths relative to the backend/ directory (parent of services/)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.token_path = os.path.join(base_dir, 'token.pickle')
        self.credentials_path = os.path.join(base_dir, 'credentials.json')

        self.creds = None
        self._authenticate()
        self.service = build('drive', 'v3', credentials=self.creds)

    def _authenticate(self):
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                self.creds = pickle.load(token)

        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_path):
                    raise FileNotFoundError(f"{self.credentials_path} not found. Please provide credentials.json from Google Cloud Console.")
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, self.SCOPES)
                self.creds = flow.run_local_server(port=0)

            with open(self.token_path, 'wb') as token:
                pickle.dump(self.creds, token)

    def get_or_create_folder(self, folder_name: str, parent_id: str = None):
        query = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        if parent_id:
            query += f" and '{parent_id}' in parents"

        results = self.service.files().list(q=query, fields="files(id, name)").execute()
        files = results.get('files', [])

        if files:
            return files[0]['id']
        else:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            if parent_id:
                file_metadata['parents'] = [parent_id]

            file = self.service.files().create(body=file_metadata, fields='id').execute()
            return file.get('id')

    def upload_file(self, file_name: str, file_bytes: bytes, folder_id: str, mime_type: str = None):
        # Auto-detect MIME type if not provided
        if mime_type is None:
            mime_type, _ = mimetypes.guess_type(file_name)
            if mime_type is None:
                mime_type = 'application/octet-stream'

        file_metadata = {
            'name': file_name,
            'parents': [folder_id]
        }
        media = MediaIoBaseUpload(io.BytesIO(file_bytes), mimetype=mime_type, resumable=True)
        file = self.service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        return file.get('id')

    def setup_course_structure(self, course_name: str, session_info: str):
        # Root: KULIAH_UNSIA
        root_id = self.get_or_create_folder('KULIAH_UNSIA')
        # Mata Kuliah
        course_id = self.get_or_create_folder(course_name, parent_id=root_id)
        # Sesi Folder
        session_id = self.get_or_create_folder(session_info, parent_id=course_id)
        return session_id
