import gspread
from google.oauth2.service_account import Credentials
import datetime as dt
import os
from dotenv import load_dotenv

load_dotenv()

# spredsheet credential
if os.path.exists('/etc/secrets/credentials.json'):
    # for render server
    credentials_file = '/etc/secrets/credentials.json'
else: 
    credentials_file = 'credentials.json'

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file(credentials_file, scopes=SCOPES)
client = gspread.authorize(creds)

spreadsheet_id = os.getenv('GOOGLE_SHEET_ID')
spreadsheet = client.open_by_key(spreadsheet_id)
worksheet = spreadsheet.worksheet('logs')

# create a new sheet, not yet tested
def _create_worksheet(title='logs', rows=100, cols=10):
    worksheet = spreadsheet.add_worksheet(title=title, rows=rows, cols=cols)
    return worksheet

def save_log(log):
  d_log={
  'platform': 'telegram',
  'media_type': 'audio',
  'format_type': 'mp3',
  'duration': 'No Duration',
  'title': 'No Title',
  'url': 'No URL'
  }
  d_log.update(log) 

  now = dt.datetime.now()
  date = now.strftime("%Y-%m-%d")
  time = now.strftime('%H:%M:%S')

  new_row = [
    date, 
    time, 
    "=ROW()-1", 
    d_log['request_from'],
    d_log['media_type'],
    d_log['format_type'],

    d_log['duration'],
    d_log['size'],
    d_log['size_on_disk'],


    d_log['platform'],
    d_log['id'],
    d_log['categories'],
    d_log['title'],
    d_log['url'],
    d_log['ext'], 
    d_log['resolution'],
    d_log['fps']

  ]
  
  worksheet.append_row(
    new_row, 
    value_input_option='USER_ENTERED'
    )

  print('\n(sheet log) ===> log saved')


# new_row = [[date, time, "=ROW()-1", 'web', 'video', 'mp4', 540, '3-4 years', 'https']]

# worksheet.update(
#   values= new_row, 
#   range_name= f'A{total_rows+1}:I{total_rows+1}'
# )

