from flask import Flask, request
import boto3
import threading
import math
from base64 import b64encode
import json

n_req = 0
req_a = [False]*50

thread_lock = threading.Lock()
sqs_req = 'https://sqs.us-east-1.amazonaws.com/975050269767/1230814262-req-queue'
sqs_res = 'https://sqs.us-east-1.amazonaws.com/975050269767/1230814262-resp-queue'

app = Flask(__name__)
sqs_client = boto3.client('sqs', region_name = 'us-east-1')
ec2_client = boto3.client('ec2', region_name = 'us-east-1')

def fetch_instance_id(ec2_n):
    ec2_inst = ec2_client.describe_instances(Filters = [{'Name' : 'tag:Name','Values' : [f"app-tier-instance-{ec2_n}"]}])
    ec2_id = ec2_inst['Reservations'][0]['Instances'][0]['InstanceId']
    return ec2_id

@app.route('/', methods=['POST'])
def request_handler():
    global n_req, req_a
    with thread_lock:
        n_req += 1
        req_curr = n_req
        req_a[req_curr - 1] = True
        
        
    if(req_curr <= 10 and req_curr > 0):
        ec2_id = fetch_instance_id(req_curr)
        ec2_client.start_instances(InstanceIds=[ec2_id])
    elif(req_curr <= 50 and req_curr > 10):
        ec2_num = math.ceil((req_curr - 10) / 4) + 10
        start_block_n = ((ec2_num - 11) * 4) + 10
        if(req_a[start_block_n] and not req_a[start_block_n + 1] and not req_a[start_block_n + 2] and not req_a[start_block_n + 3]):
            
            ec2_id = fetch_instance_id(req_curr)
            ec2_client.start_instances(InstanceIds=[ec2_id])

    file = request.files['inputFile']

    image_base64 = b64encode(file.read()).decode('utf-8')
    file_name = file.filename.split('.')[0]

    msg_body = json.dumps({"filename":file_name, "image":image_base64})
    sqs_client.send_message(QueueUrl = sqs_req,MessageBody = msg_body)

    while True:
        messages = sqs_client.receive_message(QueueUrl = sqs_res,WaitTimeSeconds = 5,MaxNumberOfMessages = 10,VisibilityTimeout = 1)
        
        if('Messages' not in messages):
            continue

        for message in messages['Messages']:
            
            msg_body = message['Body']
            res_file_name = json.loads(msg_body)['filename']
            res_pred = json.loads(msg_body)['prediction']

            if file_name == res_file_name:
                rect_hdl = message['ReceiptHandle']
                sqs_client.delete_message(QueueUrl = sqs_res,ReceiptHandle = rect_hdl)
                
                with thread_lock:
                    req_a[req_curr - 1] = False
                if(req_curr > 0 and req_curr <= 10):
                    ec2_id = fetch_instance_id(req_curr)
                    ec2_client.stop_instances(InstanceIds=[ec2_id])
                elif(req_curr > 10 and req_curr <= 50):
                    ec2_num = 10 + math.ceil((req_curr - 10) / 4)
                    start_block_n = 10 + ((ec2_num - 11) * 4)
                    if(not req_a[start_block_n] and not req_a[start_block_n + 1] and not req_a[start_block_n + 2] and not req_a[start_block_n + 3]):
                        ec2_id = fetch_instance_id(req_curr)
                        ec2_client.stop_instances(InstanceIds=[ec2_id])

                with thread_lock:n_req -= 1
                return "{}:{}".format(res_file_name, res_pred)

if __name__ == '__main__':
    app.run(host = '0.0.0.0', port = 8000, threaded = True)
