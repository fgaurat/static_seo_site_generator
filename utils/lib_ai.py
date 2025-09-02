from pprint import pprint
from openai import AzureOpenAI
import json
import re

client_gpt4o = AzureOpenAI(

)
client_o1 = AzureOpenAI(

)




def get_response(prompt,model='gpt-4o',max_tokens=800,temperature=0.7,top_p=0.95,frequency_penalty=0,presence_penalty=0,stop=None,stream=False):
    
    conf = {
        "model":model,
        "messages":prompt,
        "max_tokens":max_tokens,
        "temperature":temperature,
        "top_p":top_p,
        "frequency_penalty":frequency_penalty,
        "presence_penalty":presence_penalty,
        "stop":stop,
        "stream":stream
    }

    response = client_gpt4o.chat.completions.create(**conf)    
    return response


def is_spammed(html_file):
    messages = [
    {
        'role': 'system',
        'content': '',
    },
    {
        'role': 'user',
        'content': "Is this page spammed? "+html_file+". IMPORTANT: Answer only Yes or No",
    },
    ]


    response = get_response(messages,temperature=0,model="gpt-4o")
    content = response.choices[0].message.content
    return content