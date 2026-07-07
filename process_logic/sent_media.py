from process_logic.url_pattern import get_unique_id
import time
sent_media = dict()
# iden: {unique_id:time_sent}
# {
# 'telegram123':  {'youtuh-th':1283921    }
# }

def sent_once(identifier ,media_id):
  iden = sent_media.get(identifier, False)
  if iden:
    now = time.time()
    time_sent = iden.get(media_id, now)

    return now-time_sent<3600.0
  return False
    

def sent_media(identifier ,media_id):
  iden = sent_media.get(identifier, False)
  if iden:
    media = iden.get(media_id, False)
    if not media:
      sent_media[identifier][media_id] = time.time()
      return True
  return False




