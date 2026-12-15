"""Single bounded metadata or caption operation. stdout is a JSON protocol."""
import json, re, sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

def run():
    mode, target, start, count = sys.argv[1:]
    if mode == 'caption':
        from youtube_transcript_api import YouTubeTranscriptApi
        from requests import Session
        session = Session()
        def check(response, **kwargs):
            if response.status_code in (403,429):
                response.raise_for_status()
        session.hooks['response'].append(check)
        rows = YouTubeTranscriptApi(http_client=session).fetch(target, languages=['en','en-GB','en-US','en-AU','en-CA'])
        body = '\n'.join(f'[{int(r.start)}s] {r.text.strip()}' for r in rows if r.text.strip())
        if not body:
            return dict(status='NoCaptions')
        return dict(status='Downloaded', body=body)
    from yt_dlp import YoutubeDL
    class Logger:
        def debug(self, msg): pass
        def warning(self, msg):
            if blocked(msg): raise RuntimeError(msg)
        def error(self, msg): raise RuntimeError(msg)
    with YoutubeDL(dict(extract_flat='in_playlist',skip_download=True,quiet=True,
            playliststart=int(start),playlistend=int(start)+int(count)-1,logger=Logger(),
            retries=0,extractor_retries=0,socket_timeout=15,sleep_interval_requests=2)) as y:
        data=y.extract_info(target,download=False)
        rows=[dict(id=r['id'], title=r.get('title') or r['id'], seconds=r.get('duration'),
                   live=r.get('live_status')) for r in data['entries'] if r and r.get('id')]
        return dict(status='Scanned',rows=rows)

def blocked(msg):
    return re.search(r'429|403|captcha|sign in|too many|blocked|confirm you|rate.limit',msg,re.I)

def failure(e):
    name=type(e).__name__
    status='Deferred'
    delay=0
    response=getattr(e,'response',None)
    code=getattr(response,'status_code',None)
    detail=name+' '+re.sub(r'https?://\S+', '[URL removed]', str(e), flags=re.I)[:180]
    if code in (403,429) or blocked(name+' '+str(e)):
        if code==429 or re.search(r'\b429\b|too many requests',detail,re.I):
            detail='HTTP 429 Too Many Requests'
        elif code==403:
            detail='HTTP 403 Forbidden'
        status='Blocked'
        value=getattr(response,'headers',{}).get('Retry-After','').strip()
        if value.isdigit(): delay=int(value)
        elif value:
            try: delay=max(0,int((parsedate_to_datetime(value)-datetime.now(timezone.utc)).total_seconds())+1)
            except (TypeError,ValueError,OverflowError): pass
    elif name in ('NoTranscriptFound','TranscriptsDisabled'): status='NoCaptions'
    elif name in ('VideoUnavailable','VideoUnplayable'): status='Unavailable'
    elif isinstance(e,ImportError): status='SetupError'
    return dict(status=status,detail=detail,delay=delay)

if __name__=='__main__':
    try: result=run()
    except Exception as exc: result=failure(exc)
    print(json.dumps(result))
