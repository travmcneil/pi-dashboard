from google_auth_oauthlib.flow import InstalledAppFlow
import pickle

# The permissions we need — read-only calendar, read-only gmail, read-only tasks
SCOPES = [
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/tasks.readonly',
]

# Replace this with your actual downloaded filename
CLIENT_SECRET_FILE = 'client_secret_168651122360-gpjgjvc6u0eqltbknd1ioktfl8oid8l0.apps.googleusercontent.com.json'

def main():
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
    creds = flow.run_local_server(port=0)

    # Save the credentials for later use
    with open('token.pickle', 'wb') as token:
        pickle.dump(creds, token)

    print("Success! token.pickle has been created.")

if __name__ == '__main__':
    main()