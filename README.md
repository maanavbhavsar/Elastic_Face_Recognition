# Elastic Face Recognition

**Repository**: [https://github.com/maanavbhavsar/Elastic_Face_Recognition](https://github.com/maanavbhavsar/Elastic_Face_Recognition)

A multi-tier cloud application for face recognition using AWS IaaS. Built for CSE 546 Cloud Computing (Spring 2024). The system accepts image uploads, performs ML-based face recognition, and autoscales App Tier EC2 instances based on demand.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Web Tier   │────▶│   SQS       │────▶│  App Tier   │
│  (Flask)    │◀────│  Queues     │◀────│  (EC2 x20)  │
└─────────────┘     └─────────────┘     └──────┬──────┘
       │                    │                  │
       │                    │                  ▼
       │                    │           ┌─────────────┐
       │                    │           │     S3      │
       │                    │           │  (In/Out)   │
       │                    │           └─────────────┘
       ▼                    │
┌─────────────┐              │
│  EC2 Auto   │──────────────┘
│  Scaling    │
└─────────────┘
```

- **Web Tier**: Single Flask instance on port 8000. Receives images, forwards to SQS, returns predictions.
- **App Tier**: Up to 20 EC2 instances. Poll SQS, run face recognition, store results in S3.
- **Data Tier**: S3 buckets for input images and output classifications.

## Prerequisites

- Python 3.8+
- AWS account with configured credentials
- [Course-provided deep learning model](https://github.com/visa-lab/CSE546-Cloud-Computing) (for App Tier)

## AWS Setup

Before running, ensure you have:

1. **SQS Queues** (US-East-1):
   - `<ASU-ID>-req-queue`
   - `<ASU-ID>-resp-queue`

2. **S3 Buckets**:
   - `<ASU-ID>-in-bucket` (input images)
   - `<ASU-ID>-out-bucket` (classification results)

3. **EC2 Instances**:
   - Web Tier: `web-instance` (from Part 1)
   - App Tier: `app-tier-instance-1` through `app-tier-instance-20` (created from custom AMI)

4. **IAM Permissions**: EC2, S3, SQS full access for the instances.

> **Note**: Update the queue URLs and bucket names in `web_app.py` and `app_tier.py` with your ASU ID and AWS account ID.

## Installation

### Web Tier

```bash
pip install -r requirements.txt
```

### App Tier (on EC2 AMI)

```bash
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip3 install boto3
```

Copy the course-provided model code and `data.pt` weights to the instance, then create an AMI.

## Usage

### Running the Web Tier

```bash
python web_app.py
```

The server listens on `0.0.0.0:8000`. Use the workload generator to send requests.

### Running the App Tier

Each App Tier instance runs `app_tier.py`. It continuously polls the request queue, processes images, and sends results to the response queue.

```bash
python app_tier.py
```

### Testing

1. **Manual test** (POST an image):

   ```bash
   curl -X POST -F "inputFile=@test_00.jpg" http://<web-tier-ip>:8000/
   ```

   Expected response: `test_00:Paul` (or the person's name)

2. **Workload generator**: Use the course-provided `workload_generator.py` with `p2_grader.py` for grading.

## Project Structure

```
.
├── web_app.py          # Web Tier - Flask server + autoscaling controller
├── app_tier.py         # App Tier - SQS worker + face recognition
├── requirements.txt
├── README.md
└── model/              # (externally obtained) Face recognition model + data.pt
```

## Configuration

| File       | Variable    | Description                    |
|------------|-------------|--------------------------------|
| `web_app.py` | `sqs_req`, `sqs_res` | SQS queue URLs              |
| `app_tier.py` | `sqs_req`, `sqs_res` | SQS queue URLs              |
| `app_tier.py` | S3 bucket names      | `1230814262-in-bucket`, `1230814262-out-bucket` |

Replace `1230814262` with your ASU ID and update the account ID in queue URLs.

## Pushing to GitHub

```bash
# Initialize git (if not already)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: Elastic Face Recognition project"

# Add your GitHub remote
git remote add origin https://github.com/maanavbhavsar/Elastic_Face_Recognition.git

# Push to main branch
git branch -M main
git push -u origin main
```

> **Security**: Never commit AWS credentials or `.env` files. Use IAM roles on EC2 or environment variables for production.

## License

Academic project - CSE 546 Cloud Computing, ASU.
