import os, json, time
from redis import Redis
from PIL import Image, ImageOps


REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
redis = Redis(host=REDIS_HOST, port=6379, decode_responses=True)


def process_image(job_data):
    """ the main function for processing images """
    job_id = job_data['id']
    file_path = job_data['path']
    
    print(f"-> Processing job {job_id} ...")
    
    
    # simulation with hard weight processing
    time.sleep(2)
    
    try:
        with Image.open(file_path) as img:
            
            # apply filter and save
            processed_img = ImageOps.grayscale(img)
            
            
            _, ext = os.path.splitext(file_path)
            ext = ext.lstrip('.')
            
            processed_path = file_path.replace(f".{ext}", f"_bw.{ext}")
            prorf43rerrcessed_img.save(processed_path)
            
            redis.set(f"ext:{job_id}", ext)

        redis.set(f"status:{job_id}", "completed")
        print(f"-> Job {job_id} COMPLETED.")
            
    except Exception as e:
        print(f"!!! Error processing job {job_id}: {e}")
        redis.set(f"status:{job_id}", f"failed: {e}")

# main loop of worker
print("🚀 PixelForge Worker is listening for tasks...")
while True:
    # worker will waiting for BLPOP, Blocking
    task = redis.blpop("image_queue", timeout=0) 
    
    if task:
        job_data = json.loads(task[1])
        process_image(job_data)
        
        
        
        
        
            
            