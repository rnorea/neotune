from process_logic.url_pattern import get_unique_id
existing_media = dict()

# defualt media for testing

# i = get_unique_id('https://youtu.be/P8BLkulZGX8?si=A2cKlzBHjNO9-1w4', 'mp3')
# j = get_unique_id('https://www.youtube.com/watch?v=LfX6JxfND44&list=RDLfX6JxfND44&start_radio=1', 'mp4')
# existing_media = {
#   i: {
#     'user_id': '160955ea-27f8-400f-bddc-ddb54d762626',
#     'title': 'La Mentira',
#     'size': '10',
#     'file_path': '~\temp\160955ea-27f8-400f-bddc-ddb54d762626\La Mentira.mp3'
#   },
#   j: {
#     'user_id': '160955ea-27f8-400f-bddc-ddb54d762626',
#     'title': 'La Mentira',
#     'size': '10',
#     'file_path': '~\temp\160955ea-27f8-400f-bddc-ddb54d762626\La Mentira.mp3'
#   }
# }

# {url_info}

def has_media(media_id):
  return media_id in existing_media

def get_media_all():
  return existing_media

def get_media(unique_id):
  return existing_media.get(unique_id)

def add_media(media_id, media_data):
  if not has_media(media_id):
    existing_media[media_id] = media_data
    return True
  return False

def remove_media(media_id):
  if has_media(media_id):
    del existing_media[media_id]
    return True
  return False
   
if __name__ == '__main__':
  while True:
    print('media list: ', existing_media)
    i = input('Add media (id): ')
    d = input('Add media (data): ')
    a = add_media(i, d)
    print(a, ' media list: ', existing_media)
    ri = input('Remove media (id): ')
    r = remove_media(ri)
    print(r, ' media list: ', existing_media)