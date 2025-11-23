#!/usr/bin/env python3
"""
Test Client for Distributed Job Execution Platform

This script demonstrates how to interact with the platform programmatically.
"""

import requests
import time
import sys
from pathlib import Path

API_URL = "http://localhost:8000"

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def check_health():
    """Check platform health"""
    print_header("Health Check")
    try:
        response = requests.get(f"{API_URL}/health")
        health = response.json()
        print(f"Status: {health['status']}")
        print(f"Redis: {health['redis']}")
        print(f"Queue Size: {health['queue_size']}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def submit_job(script_path, user_id="test_user", timeout=60):
    """Submit a job"""
    print_header(f"Submitting Job: {script_path}")
    
    try:
        with open(script_path, "rb") as f:
            response = requests.post(
                f"{API_URL}/jobs/submit",
                params={"user_id": user_id, "timeout": timeout},
                files={"script": f}
            )
            
        if response.status_code == 201:
            job = response.json()
            print(f"✓ Job submitted successfully!")
            print(f"  Job ID: {job['id']}")
            print(f"  Status: {job['status']}")
            print(f"  User: {job['user_id']}")
            print(f"  Script: {job['script_name']}")
            return job['id']
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.json())
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_job_status(job_id):
    """Check job status"""
    try:
        response = requests.get(f"{API_URL}/jobs/{job_id}")
        job = response.json()
        return job['status']
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def wait_for_completion(job_id, max_wait=120):
    """Wait for job to complete"""
    print_header(f"Waiting for Job Completion: {job_id}")
    
    start_time = time.time()
    while True:
        elapsed = time.time() - start_time
        if elapsed > max_wait:
            print(f"⏱️  Timeout waiting for job (>{max_wait}s)")
            return False
        
        status = check_job_status(job_id)
        if status:
            print(f"  Status: {status} (elapsed: {elapsed:.1f}s)")
            
            if status in ["completed", "failed", "timeout", "cancelled"]:
                print(f"✓ Job finished with status: {status}")
                return True
        
        time.sleep(2)

def get_job_output(job_id):
    """Get job output and results"""
    print_header(f"Job Output: {job_id}")
    
    try:
        response = requests.get(f"{API_URL}/jobs/{job_id}/output")
        output = response.json()
        
        print(f"Status: {output['status']}")
        print(f"Exit Code: {output['exit_code']}")
        
        if output.get('duration'):
            print(f"Duration: {output['duration']:.2f}s")
        
        if output.get('output'):
            print(f"\n--- OUTPUT ---")
            print(output['output'])
        
        if output.get('error'):
            print(f"\n--- ERROR ---")
            print(output['error'])
            
        return output
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def get_statistics():
    """Get platform statistics"""
    print_header("Platform Statistics")
    
    try:
        response = requests.get(f"{API_URL}/stats")
        stats = response.json()
        
        print(f"Total Jobs: {stats['total_jobs']}")
        print(f"Pending: {stats['pending_jobs']}")
        print(f"Running: {stats['running_jobs']}")
        print(f"Completed: {stats['completed_jobs']}")
        print(f"Failed: {stats['failed_jobs']}")
        print(f"Queue Size: {stats['queue_size']}")
        
        return stats
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_workflow(script_path, timeout=60):
    """Complete test workflow"""
    print("\n" + "🚀 " * 20)
    print("  DISTRIBUTED JOB EXECUTION PLATFORM - TEST CLIENT")
    print("🚀 " * 20)
    
    # Check health
    if not check_health():
        print("\n❌ Platform is not healthy. Exiting.")
        return False
    
    # Submit job
    job_id = submit_job(script_path, timeout=timeout)
    if not job_id:
        print("\n❌ Failed to submit job. Exiting.")
        return False
    
    # Wait for completion
    if wait_for_completion(job_id):
        # Get output
        get_job_output(job_id)
    
    # Show statistics
    get_statistics()
    
    print("\n" + "=" * 60)
    print("  Test completed!")
    print("=" * 60 + "\n")
    
    return True

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python test_client.py <script_path> [timeout]")
        print("\nExamples:")
        print("  python test_client.py example_jobs/hello_world.py")
        print("  python test_client.py example_jobs/data_processing.py 120")
        print("\nAvailable example scripts:")
        examples_dir = Path("example_jobs")
        if examples_dir.exists():
            for script in examples_dir.glob("*.py"):
                print(f"  - {script}")
        sys.exit(1)
    
    script_path = sys.argv[1]
    timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    
    if not Path(script_path).exists():
        print(f"❌ Script not found: {script_path}")
        sys.exit(1)
    
    test_workflow(script_path, timeout)

if __name__ == "__main__":
    main()


