import os
import json
import time
from redis import Redis
from PIL import Image, ImageOps


REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
redis = Redis(host=REDIS_HOST, port=6379, decode_responses=True)


def process_image(job_data):
    job_id = job_data['id']
    file_path = job_data['path']

    print(f"Processing job {job_id} ...")

    # simulate some processing time
    time.sleep(2)

    try:
        img = Image.open(file_path)
        # convert to grayscale
        gray_img = ImageOps.grayscale(img)

        _, ext = os.path.splitext(file_path)
        ext = ext.lstrip('.')

        new_path = file_path.replace(f".{ext}", f"_bw.{ext}")
        gray_img.save(new_path)

        redis.set(f"ext:{job_id}", ext)
        redis.set(f"status:{job_id}", "completed")
        print(f"Job {job_id} done!")

    except Exception as e:
        print(f"Error with job {job_id}: {e}")
        redis.set(f"status:{job_id}", f"failed: {str(e)}")


# worker main loop
print("PixelForge Worker ready...")
while True:
    task = redis.blpop("image_queue", timeout=0)

    if task:
        job_data = json.loads(task[1])
        process_image(job_data)
