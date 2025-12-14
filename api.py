import os
import uuid
import json
from sanic import Sanic, response
from redis import Redis


app = Sanic("PixelForgeAPI")

# config
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
redis = Redis(host=REDIS_HOST, port=6379, decode_responses=True)

# uploads folder
UPLOAD_FOLDER = '/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.post("/uploads")
async def upload_image(request):
    # check if image is provided
    if not request.files.get('image'):
        return response.json({"error": "No image uploaded"}, status=400)

    image_file = request.file.get('image')
    job_id = str(uuid.uuid4())

    # save the image
    file_ext = image_file.name.split('.')[-1]
    file_path = os.path.join(UPLOAD_FOLDER, f"{job_id}.{file_ext}")
    with open(file_path, "wb") as f:
        f.write(image_file.body)

    # queue the job
    job_data = json.dumps({"id": job_id, "path": file_path, "filter": "grayscale"})
    redis.rpush("image_queue", job_data)

    # set initial status
    redis.set(f"status: {job_id}", "queued")

    return response.json({
        "status": "Job received and queued",
        "job_id": job_id,
        "check_url": f"/status/{job_id}"
    })


@app.get("/status/<job_id>")
async def check_status(request, job_id):
    # get status from redis
    status = redis.get(f"status: {job_id}")
    if not status:
        return response.json({"error": "Job not found"}, status=404)

    if status == "completed":
        file_ext = redis.get(f'ext:{job_id}') or 'jpg'
        return response.json({
            "job_id": job_id,
            "status": "completed",
            "result_path": f"{job_id}_bw.{file_ext}"
        })

    return response.json({"job_id": job_id, "status": status})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
