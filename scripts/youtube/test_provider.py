from yt_dlp import YoutubeDL
import sys, unittest
from unittest.mock import patch
from types import SimpleNamespace
from provider import run, failure

class ProviderTests(unittest.TestCase):
    def test_block(self):
        err = Exception('429 Too Many Requests')
        err.response = SimpleNamespace(headers={'Retry-After':'900'})
        self.assertEqual(failure(err)['delay'],900)
        self.assertEqual(failure(err)['status'],'Blocked')
        self.assertEqual(failure(TimeoutError())['status'],'Deferred')

    def test_http_429_without_retry_after(self):
        err = Exception('Request failed at https://www.youtube.com/api/timedtext?key=private')
        err.response = SimpleNamespace(status_code=429, headers={})
        self.assertEqual(failure(err), dict(status='Blocked', detail='HTTP 429 Too Many Requests', delay=0))
        err.response.headers['Retry-After'] = ' 3600 '
        self.assertEqual(failure(err)['delay'], 3600)

    def test_do_not_print_signed_urls(self):
        err = Exception('429 Client Error for url: https://example.org/?secret=token')
        self.assertEqual(failure(err)['detail'], 'HTTP 429 Too Many Requests')
        self.assertNotIn('secret', failure(TimeoutError('https://example.org/?secret=token'))['detail'])

    @patch('youtube_transcript_api.YouTubeTranscriptApi.fetch')
    def test_captions(self, fetch):
        sys.argv=['','caption','7j3IMasRxJc','1','5']
        fetch.return_value=[SimpleNamespace(text=' hello ',start=4.2)]
        self.assertEqual(run()['body'],'[4s] hello')
        fetch.return_value=[]
        self.assertEqual(run()['status'],'NoCaptions')

    @patch.object(YoutubeDL,'extract_info')
    def test_playlist(self,extract):
        sys.argv=['','scan','https://www.youtube.com/@Example/videos','1','10']
        extract.return_value={'entries':[{'id':'7j3IMasRxJc'}]}
        self.assertEqual(run()['rows'][0]['id'],'7j3IMasRxJc')
        extract.assert_called_once_with(sys.argv[2],download=False)

if __name__=='__main__': unittest.main()
