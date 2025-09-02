#!/usr/bin/env python
import os
import sys
from pprint import pprint
import json
import logging
import argparse
from glob import glob
import requests

# Set up logging
logging.basicConfig(level=logging.INFO)

def main(project_directory, data_directory):
    assets_dir = os.path.join(project_directory, "assets")
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir,exist_ok=True)
    
    all_json = []
    for json_file in glob(os.path.join(data_directory, '*.json')):
        with open(json_file, 'r') as f:
            data = json.load(f)
            items = data['tasks'][0]['result'][0]['items'] if 'tasks' in data and 'result' in data['tasks'][0] and 'items' in data['tasks'][0]['result'][0] else []
            if items:
                for item in items:
                    if 'main_image' in item and item['main_image']:
                        main_image = item['main_image']
                        cid = item['cid']
                        # download main_image and store in assets_dir using requests
                        jpg_image_file = os.path.join(assets_dir, f"{cid}.jpg")
                        webp_image_file = os.path.join(assets_dir, f"{cid}.webp")
                        # test if jpg_image_file exists
                        if os.path.exists(webp_image_file):
                            logging.info(f"Image for CID {cid} already exists, skipping download.")
                            continue
                        response = requests.get(main_image)
                        if response.status_code == 200:
                            with open(jpg_image_file, 'wb') as img_file:
                                logging.info(f"Downloading image for CID {cid} from {main_image}")
                                img_file.write(response.content)
                                # convert to webp with cweb command
                                logging.info(f"Converting image for CID {cid} to webp format")
                                os.system(f"cwebp -q 80 {jpg_image_file} -o {webp_image_file}")
                                if os.path.exists(webp_image_file):
                                    os.remove(jpg_image_file)
                        else:
                            logging.error(f"Failed to download {main_image}")
                    else:
                        logging.warning(f"No main_image found for item with CID {item.get('cid', 'unknown')} generate from https://placehold.co/")
                        placeholder_url = f"https://placehold.co/600x400?text={item.get('title', 'Monte escalier').replace(' ', '+')}"
                        response = requests.get(placeholder_url)
                        if response.status_code == 200:
                            with open(os.path.join(assets_dir, f"{item.get('cid', 'unknown')}.jpg"), 'wb') as img_file:
                                logging.info(f"Downloading placeholder image for CID {item.get('cid', 'unknown')} from {placeholder_url}")
                                img_file.write(response.content)
                                # convert to webp with cweb command
                                logging.info(f"Converting placeholder image for CID {item.get('cid', 'unknown')} to webp format")
                                os.system(f"cwebp -q 80 {os.path.join(assets_dir, f'{item.get('cid', 'unknown')}.jpg')} -o {os.path.join(assets_dir, f'{item.get('cid', 'unknown')}.webp')}")
                                if os.path.exists(os.path.join(assets_dir, f"{item.get('cid', 'unknown')}.webp")):
                                    os.remove(os.path.join(assets_dir, f"{item.get('cid', 'unknown')}.jpg"))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Download business images')
    parser.add_argument('project_directory', type=str,help='Project directory')
    parser.add_argument('data_directory', type=str,help='Business data directory')
    args = parser.parse_args()
    main(args.project_directory, args.data_directory)
