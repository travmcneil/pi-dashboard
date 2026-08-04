import pickle
import json
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

def load_credentials():
    with open('token.pickle', 'rb') as f:
        creds = pickle.load(f)
    # Refresh the token if it's expired — this happens silently, no browser needed
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open('token.pickle', 'wb') as f:
            pickle.dump(creds, f)
    return creds

def get_calendar_events(creds, max_results=5):
    service = build('calendar', 'v3', credentials=creds)
    now = datetime.utcnow().isoformat() + 'Z'
    events_result = service.events().list(
        calendarId='primary',
        timeMin=now,
        maxResults=max_results,
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    events = events_result.get('items', [])

    parsed = []
    for e in events:
        start = e['start'].get('dateTime', e['start'].get('date'))
        parsed.append({
            'summary': e.get('summary', '(no title)'),
            'start': start
        })
    return parsed

def get_unread_email(creds, max_results=5):
    service = build('gmail', 'v1', credentials=creds)
    results = service.users().messages().list(
        userId='me', labelIds=['INBOX', 'UNREAD'], maxResults=max_results
    ).execute()
    messages = results.get('messages', [])

    parsed = []
    for msg in messages:
        msg_data = service.users().messages().get(
            userId='me', id=msg['id'], format='metadata',
            metadataHeaders=['From', 'Subject']
        ).execute()
        headers = {h['name']: h['value'] for h in msg_data['payload']['headers']}
        parsed.append({
            'from': headers.get('From', 'Unknown'),
            'subject': headers.get('Subject', '(no subject)')
        })
    return parsed

def get_tasks(creds, max_results=10):
    service = build('tasks', 'v1', credentials=creds)
    tasklists = service.tasklists().list().execute().get('items', [])
    if not tasklists:
        return []

    tasklist_id = tasklists[0]['id']
    tasks_result = service.tasks().list(
        tasklist=tasklist_id, maxResults=max_results, showCompleted=False
    ).execute()
    tasks = tasks_result.get('items', [])

    return [
        {
            'title': t.get('title', '(no title)'),
            'due': t.get('due')  # e.g. '2026-08-10T00:00:00.000Z', or None if no due date
        }
        for t in tasks
    ]

def main():
    creds = load_credentials()

    data = {
        'fetched_at': datetime.now().isoformat(),
        'events': get_calendar_events(creds),
        'emails': get_unread_email(creds),
        'tasks': get_tasks(creds),
    }

    with open('dashboard_data.json', 'w') as f:
        json.dump(data, f, indent=2)

    print(f"Saved {len(data['events'])} events, {len(data['emails'])} emails, {len(data['tasks'])} tasks")

if __name__ == '__main__':
    main()
