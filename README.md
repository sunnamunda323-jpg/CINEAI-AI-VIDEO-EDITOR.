# CINEAI Cloud Starter

A mobile-friendly video upload and processing starter. This is a functional MVP foundation, not a Hollywood-grade generative AI system.

## Run locally
```bash
python -m venv .venv
# activate the environment, then:
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```
Open http://127.0.0.1:8000

## Requirements
- Python 3.10+
- FFmpeg installed and available on PATH

## Deploy
Deploy as a Docker web service on a host that supports FFmpeg and persistent/temporary file storage. Set a suitable upload limit and storage policy before public use.

## Current features
- Upload a video
- Preview uploaded video
- Basic FFmpeg enhancement preset (scale/pad, mild denoise, contrast/saturation, audio loudness normalization)
- Download processed output

## Important
This starter does not include generative scene creation, professional VFX, guaranteed 4K upscaling, or a trained AI editing model. Those require separate model/API integrations and GPU/cloud infrastructure.
