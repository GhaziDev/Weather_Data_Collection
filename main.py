import requests
from dotenv import load_dotenv
import json
import asyncio
from os import getenv
from kafka import KafkaConsumer,KafkaProducer
from kafka.errors import KafkaError
import ast


load_dotenv()
api:str = getenv("API")
producer = KafkaProducer(bootstrap_servers=['localhost:9092'], value_serializer=lambda v: json.dumps(v).encode("utf-8"))
consumer = KafkaConsumer('weather-data',auto_offset_reset='earliest',consumer_timeout_ms=3000,
    enable_auto_commit=True,value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                         bootstrap_servers=['localhost:9092'])

data = []
'''
there are data I need to supply to fetch weather stats


'''


def construct_api(api, **kwargs):

    for i in kwargs:
        try:
            api+=f"{i}={kwargs[i]}&"
        except:
            continue
    return api[0:-1]


def collect_weather_data(api):
    try:
        response = requests.get(api)
        producer.send('weather-data',value=response.json())
        producer.flush() # clear data buffer
        print("producer flushed the buffer")
        
    except KafkaError as error:
        print(error)
        raise Exception("Fetching failed")


def consume_weather_data():
    print("is it reaching here")
    for message in consumer:
        #print(message.value)
        #transform data then
        data.append({'time':message.value['hourly']['time'],'temperature':message.value['hourly']['temperature_2m']})
    #return data
        
def load_data():

    #then load here

    with open('newfile','w') as file_:
        file_.write(f"{data[0]['time'][0]}, {data[0]['temperature'][0]}\n")



DEFAULT_PARAMS = {
    "latitude": -36.8485,
    "longitude": 174.7633,
    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
    "hourly": "temperature_2m,precipitation,wind_speed_10m",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
    "timezone": "auto",
}

api = construct_api(api,**DEFAULT_PARAMS)
collect_weather_data(api)
consume_weather_data()
#print(data)

load_data()

# map hour to temprature and perciptions, keep temperature in celicius.

