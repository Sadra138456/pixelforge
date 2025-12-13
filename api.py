import os, uuid, json
from sanic import Sanic, response
from redis import Redis



app = Sanic("PixelForgeAPI")

# settings and config as code
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
redis = Redis(host=REDIS_HOST, port=6379, decode_responses=True)


# the common folder
UPLOAD_FOLDER = '/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# upload way
@app.post("/uploads")
async def upload_image(request):
    """
    getting the images and sending them into waitlist
    """
    if not request.files.get('image'):
        return response.json({"error": "No image uploaded"}, status=400)
    
    image_file = request.file.get('image')
    job_id = str(uuid.uuid4())
    
    
    
    
    # save markdown file
    file_extention = image_file.name.split('.')[-1]
    file_path = os.path.join(UPLOAD_FOLDER, f"{job_id}.{file_extention}")
    with open(file_path, "wb") as f:
        f.write(image_file.body)
    
    
    # creation job in redis waitlist
    job_data = json.dumps({"id": job_id, "path": file_path, "filter": "grayscale"})
    # Rpush or add to the end of the queue
    redis.rpush("image_queue", job_data)
    
    
    # setting up the first status
    redis.set(f"status: {job_id}", "queued")
    
    return response.json({
        "status": "Job recevied and queued immediately",
        "job_id": job_id,
        "check_url": f"/status/{job_id}"       
    })
    
    
# checking for status way 2
@app.get("/status/<job_id>")
async def check_status(request, job_id):
    """
    checking the processing in redis
    """
    status = redis.get(f"status: {job_id}")
    if not status:
        return response.json({"error": "Job not found or expired"}, status=404)
    
    if status == "completed":
         file_ext = redis.get(f'ext:{job_id}') if redis.get(f'ext: {job_id}') else 'jpg'
         return response.json({
             "job_id": job_id,
             "status": "completed",
             "result_path": f"/uploads/{job_id}_bw.{file_ext}"     
         })
         
    return response.json({"job_id": job_id, "status": status})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)