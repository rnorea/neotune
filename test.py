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
  for i,j in d_log.items():
    print(i, j)

save_log({
  'platform': 'web',
  'media_type': 'audio',
  'format_type': 'mp3',
  'duration': 500,
  'title': 'hi',
  'url': 'No URL'

  })
