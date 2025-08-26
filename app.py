from flask import Flask, request, jsonify
import yt_dlp
import os

app = Flask(__name__)

@app.route('/api/fetch', methods=['GET'])
def fetch_audio():
    video_id = request.args.get('video_id')
    if not video_id:
        return jsonify({"error": "Missing video_id"}), 400

    ydl_opts = {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'skip_download': False,
        'writeinfojson': False,
        'writethumbnail': False,
        'default_search': 'auto',
        'outtmpl': '/tmp/audio.%(ext)s'
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f'https://www.youtube.com/watch?v={video_id}', download=False)
            formats = info.get('formats', [])
            audio_formats = [f for f in formats if f.get('vcodec') == 'none' and f.get('acodec') != 'none']
            if not audio_formats:
                return jsonify({"error": "No audio stream found"}), 500

            # 取最高质量音频
            audio_url = max(audio_formats, key=lambda x: x.get('abr', 0)).get('url')

            return jsonify({
                "status": "success",
                "data": {
                    "title": info.get('title'),
                    "author": info.get('uploader'),
                    "audio_url": audio_url,
                    "duration": info.get('duration')
                }
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 3000)))