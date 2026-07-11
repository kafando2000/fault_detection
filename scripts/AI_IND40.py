import joblib
import paho.mqtt.client as mqtt
import time
import pandas as pd

model = joblib.load('best_model_final.pkl')

# function to import the data and reorder and change hearders name
def retrieve_sensor_data(csv_file_path):
     Data = pd.read_csv(csv_file_path)
     Data = Data[['type','air','process','speed','torque','wear']]

     Data.rename(
          columns={
               'type':'Type',
               'air':'Air temperature [K]',
               'process':'Process temperature [K]',
               'speed':'Rotational speed [rpm]',
               'torque': 'Torque [Nm]',
               'wear':'Tool wear [min]'
          },
          inplace=True
     )
     return Data
    
# Load the simulated sensor data
Mydata = retrieve_sensor_data('simulated_sensors.csv')

 
def on_connect(client, userdata, flags, rc):
    pass


# Callback pour la réception de messages
def on_message(client, userdata, msg):
    pass

# Créer un client MQTT
client = mqtt.Client(client_id="THOMAS_PC", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)


factory = "factory"
machine ='machine_ai4i_01'
data_source = ['sensor','prediction']

sensor_topics =['air','process','speed','torque','wear']

predictions_topics=['status','proba']


try:
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect("localhost", 1883, 60)

    while True:  
           for index, row in Mydata.iterrows():
                print("Nouvel envoi de données :")
                # sensors data topics and data to publish
                air_topic = f"{factory}/{machine}/{data_source[0]}/{sensor_topics[0]}" 
                air_temp = row['Air temperature [K]']

                process_topic = f"{factory}/{machine}/{data_source[0]}/{sensor_topics[1]}" 
                process_temp = row['Process temperature [K]']

                speed_topic = f"{factory}/{machine}/{data_source[0]}/{sensor_topics[2]}" 
                speed = row['Rotational speed [rpm]']

                torque_topic = f"{factory}/{machine}/{data_source[0]}/{sensor_topics[3]}" 
                torque = row['Torque [Nm]']

                wear_topic = f"{factory}/{machine}/{data_source[0]}/{sensor_topics[4]}" 
                wear = row['Tool wear [min]']

                # predictions result topics
                status_topic = f"{factory}/{machine}/{data_source[1]}/{predictions_topics[0]}" 
                proba_topic = f"{factory}/{machine}/{data_source[1]}/{predictions_topics[1]}" 
                # predict the value
                frame = row.to_frame().T
                status = model.predict(frame)
                probabilities = model.predict_proba(frame)
                proba = probabilities[0][1]

                # publish data for sensor
                client.publish(air_topic, air_temp)
                client.publish(process_topic,process_temp )
                client.publish(speed_topic,speed)
                client.publish(torque_topic,torque)
                client.publish(wear_topic,wear)

                # publish data for prediction
                client.publish(status_topic, int(status[0]))
                client.publish(proba_topic, proba)

                # display published data
                print(f"{air_topic} → {air_temp}")
                print(f"{process_topic} → {process_temp}")
                print(f"{speed_topic} → {speed}")
                print(f"{torque_topic} → {torque}")
                print(f"{wear_topic} → {wear}")
                print(f"{status_topic} → {int(status[0])}")
                print(f"{proba_topic} → {proba}")
                time.sleep(0.1)  # whait for 0.1 second before sending the next data row
except KeyboardInterrupt: 
    print("\nDéconnexion...")
    client.disconnect()  # Disconnect properly from the MQTT server
