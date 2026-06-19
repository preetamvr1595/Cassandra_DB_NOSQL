import csv
import random
import time
import uuid
from datetime import datetime, timedelta
from faker import Faker

try:
    from cassandra.cluster import Cluster
    from cassandra import ConsistencyLevel
    from cassandra.query import SimpleStatement
    from pymongo import MongoClient
except ImportError:
    print("Dependencies missing. Run: pip install cassandra-driver pymongo Faker")
    exit(1)

fake = Faker()

NUM_SENSORS = 50
NUM_READINGS = 20000

# Cassandra Settings
CASSANDRA_HOST = '127.0.0.1'
KEYSPACE = 'smart_city'

# MongoDB Settings
MONGO_URI = 'mongodb://127.0.0.1:27017/'
MONGO_DB = 'smart_city'

REALISTIC_LOCATIONS = [
    "MG Road", "Railway Station", "Bus Stand", "University", "Hospital",
    "Airport", "Tech Park", "Industrial Area", "Residential Area", "Market Area"
]

def setup_cassandra():
    try:
        cluster = Cluster([CASSANDRA_HOST])
        session = cluster.connect()
        
        session.execute(f"""
            CREATE KEYSPACE IF NOT EXISTS {KEYSPACE}
            WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': '3'}}
            """)
        session.set_keyspace(KEYSPACE)
        
        session.execute("""
            CREATE TABLE IF NOT EXISTS sensors (
                sensor_id text PRIMARY KEY,
                name text,
                location text,
                latitude double,
                longitude double,
                status text
            )
            """)
        
        session.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                reading_id uuid,
                sensor_id text,
                timestamp timestamp,
                temperature double,
                humidity double,
                aqi int,
                noise_level double,
                location text,
                PRIMARY KEY ((sensor_id), timestamp)
            ) WITH CLUSTERING ORDER BY (timestamp DESC)
            """)
        
        session.execute("""
            CREATE TABLE IF NOT EXISTS location_readings (
                location text,
                timestamp timestamp,
                reading_id uuid,
                sensor_id text,
                temperature double,
                humidity double,
                aqi int,
                noise_level double,
                PRIMARY KEY ((location), timestamp)
            ) WITH CLUSTERING ORDER BY (timestamp DESC)
            """)
            
        session.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                alert_id uuid,
                sensor_id text,
                timestamp timestamp,
                alert_type text,
                severity text,
                value double,
                location text,
                PRIMARY KEY ((severity), timestamp, alert_id)
            ) WITH CLUSTERING ORDER BY (timestamp DESC)
            """)
            
        session.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                test_id uuid PRIMARY KEY,
                test_name text,
                timestamp timestamp,
                records_inserted int,
                time_taken double,
                throughput double
            )
            """)
            
        session.execute("""
            CREATE TABLE IF NOT EXISTS consistency_metrics (
                test_id uuid PRIMARY KEY,
                consistency_level text,
                read_latency double,
                write_latency double,
                timestamp timestamp
            )
            """)
        
        print("Cassandra keyspace and all tables created successfully.")
        return session
    except Exception as e:
        print(f"Failed to connect to Cassandra: {e}")
        return None

def setup_mongodb():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        client.admin.command('ping')
        db = client[MONGO_DB]
        print("Connected to MongoDB successfully.")
        return db
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        return None

def determine_alert(temperature, aqi, noise):
    # Critical
    if temperature > 45: return "Temperature", "Critical", temperature
    if aqi > 300: return "AQI", "Critical", aqi
    if noise > 100: return "Noise", "Critical", noise
    # Medium
    if temperature > 40: return "Temperature", "Medium", temperature
    if aqi > 200: return "AQI", "Medium", aqi
    if noise > 90: return "Noise", "Medium", noise
    # Low
    if temperature > 35: return "Temperature", "Low", temperature
    if aqi > 150: return "AQI", "Low", aqi
    if noise > 80: return "Noise", "Low", noise
    return None, None, None

def run_consistency_tests(session):
    print("\nRunning Consistency Tests...")
    levels = [
        ("ONE", ConsistencyLevel.ONE),
        ("QUORUM", ConsistencyLevel.QUORUM),
        ("ALL", ConsistencyLevel.ALL)
    ]
    
    test_location = "ConsistencyTestLoc"
    test_id = uuid.uuid4()
    
    for name, level in levels:
        t0 = time.time()
        write_latency = -1.0
        read_latency = -1.0
        
        try:
            # write
            write_query = SimpleStatement(
                "INSERT INTO location_readings (location, timestamp, temperature) VALUES (%s, %s, %s)",
                consistency_level=level
            )
            session.execute(write_query, (test_location, datetime.now(), 25.0))
            write_latency = time.time() - t0
            
            # read
            t1 = time.time()
            read_query = SimpleStatement(
                "SELECT * FROM location_readings WHERE location=%s LIMIT 1",
                consistency_level=level
            )
            session.execute(read_query, (test_location,))
            read_latency = time.time() - t1
            print(f"Consistency {name} succeeded.")
        except Exception as e:
            print(f"Consistency {name} failed: {e}")
            
        session.execute(
            "INSERT INTO consistency_metrics (test_id, consistency_level, read_latency, write_latency, timestamp) VALUES (%s, %s, %s, %s, %s)",
            (uuid.uuid4(), name, read_latency, write_latency, datetime.now())
        )

def generate_data(cassandra_session, mongo_db):
    print("Generating Sensors...")
    sensors = []
    
    # Base lat/lon for the city (e.g., center of Bangalore)
    base_lat = 12.9716
    base_lon = 77.5946
    
    for i in range(1, NUM_SENSORS + 1):
        sensor_id = f"S{i:03d}"
        location = REALISTIC_LOCATIONS[i % len(REALISTIC_LOCATIONS)]
        
        # Add slight random offset to lat/lon so they scatter on a map
        lat_offset = random.uniform(-0.05, 0.05)
        lon_offset = random.uniform(-0.05, 0.05)
        
        sensor = {
            "sensor_id": sensor_id,
            "name": f"Sensor-{location}-{sensor_id}",
            "location": location,
            "latitude": round(base_lat + lat_offset, 6),
            "longitude": round(base_lon + lon_offset, 6),
            "status": "Active" if random.random() > 0.1 else "Maintenance"
        }
        sensors.append(sensor)
        
        if cassandra_session:
            cassandra_session.execute(
                "INSERT INTO sensors (sensor_id, name, location, latitude, longitude, status) VALUES (%s, %s, %s, %s, %s, %s)",
                (sensor['sensor_id'], sensor['name'], sensor['location'], sensor['latitude'], sensor['longitude'], sensor['status'])
            )
    
    if mongo_db is not None:
        mongo_db.sensors.delete_many({})
        mongo_db.sensors.insert_many(sensors)
        
    if cassandra_session:
        print("Truncating existing Cassandra tables...")
        cassandra_session.execute("TRUNCATE sensor_readings")
        cassandra_session.execute("TRUNCATE location_readings")
        cassandra_session.execute("TRUNCATE alerts")
        
    print(f"Generated and inserted {len(sensors)} sensors.")
    
    print(f"Generating {NUM_READINGS} Readings and computing Alerts...")
    readings = []
    alerts = []
    
    base_time = datetime.now()
    start_time_cassandra = time.time()
    cassandra_insert_time = 0
    cassandra_futures = []
    
    mongo_batch = []
    mongo_alerts_batch = []
    mongo_insert_time = 0

    if mongo_db is not None:
        mongo_db.readings.delete_many({})
        mongo_db.alerts.delete_many({})

    for i in range(NUM_READINGS):
        sensor = random.choice(sensors)
        timestamp = base_time - timedelta(minutes=random.randint(0, 30 * 24 * 60))
        reading_id = uuid.uuid4()
        
        # Adjust random generation to occasionally hit alert thresholds
        temp = round(random.uniform(10.0, 48.0), 2)
        hum = round(random.uniform(20.0, 95.0), 2)
        aqi = random.randint(20, 350)
        noise = round(random.uniform(40.0, 110.0), 2)
        
        reading = {
            "reading_id": reading_id,
            "sensor_id": sensor['sensor_id'],
            "timestamp": timestamp,
            "temperature": temp,
            "humidity": hum,
            "aqi": aqi,
            "noise_level": noise,
            "location": sensor['location']
        }
        readings.append(reading)
        
        alert_type, severity, val = determine_alert(temp, aqi, noise)
        alert = None
        if alert_type:
            alert = {
                "alert_id": uuid.uuid4(),
                "sensor_id": sensor['sensor_id'],
                "timestamp": timestamp,
                "alert_type": alert_type,
                "severity": severity,
                "value": val,
                "location": sensor['location']
            }
            alerts.append(alert)
        
        # Cassandra Insert
        if cassandra_session:
            t0 = time.time()
            # Insert Reading
            cassandra_futures.append(cassandra_session.execute_async(
                """INSERT INTO sensor_readings (reading_id, sensor_id, timestamp, temperature, humidity, aqi, noise_level, location) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (reading['reading_id'], reading['sensor_id'], reading['timestamp'], reading['temperature'], 
                 reading['humidity'], reading['aqi'], reading['noise_level'], reading['location'])
            ))
            # Insert Location Reading
            cassandra_futures.append(cassandra_session.execute_async(
                """INSERT INTO location_readings (reading_id, sensor_id, timestamp, temperature, humidity, aqi, noise_level, location) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (reading['reading_id'], reading['sensor_id'], reading['timestamp'], reading['temperature'], 
                 reading['humidity'], reading['aqi'], reading['noise_level'], reading['location'])
            ))
            # Insert Alert
            if alert:
                cassandra_futures.append(cassandra_session.execute_async(
                    """INSERT INTO alerts (alert_id, sensor_id, timestamp, alert_type, severity, value, location)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (alert['alert_id'], alert['sensor_id'], alert['timestamp'], alert['alert_type'], alert['severity'], alert['value'], alert['location'])
                ))
            
            # Wait in batches of 1500 to avoid memory/driver overload
            if len(cassandra_futures) >= 1500:
                for f in cassandra_futures:
                    try:
                        f.result()
                    except Exception:
                        pass
                cassandra_futures = []
                
            cassandra_insert_time += (time.time() - t0)
            
        # Mongo Insert Prep
        if mongo_db is not None:
            mongo_reading = reading.copy()
            mongo_reading['reading_id'] = str(reading_id)
            mongo_batch.append(mongo_reading)
            
            if alert:
                m_alert = alert.copy()
                m_alert['alert_id'] = str(alert['alert_id'])
                mongo_alerts_batch.append(m_alert)
            
            if len(mongo_batch) >= 1000:
                t0 = time.time()
                mongo_db.readings.insert_many(mongo_batch)
                if mongo_alerts_batch:
                    mongo_db.alerts.insert_many(mongo_alerts_batch)
                mongo_insert_time += (time.time() - t0)
                mongo_batch = []
                mongo_alerts_batch = []
                
        if i % 5000 == 0 and i > 0:
            print(f"Generated {i} readings...")
            
    # Resolve remaining Cassandra futures
    if cassandra_session and len(cassandra_futures) > 0:
        t0 = time.time()
        for f in cassandra_futures:
            try:
                f.result()
            except Exception:
                pass
        cassandra_insert_time += (time.time() - t0)
            
    # Insert remaining mongo batch
    if mongo_db is not None and len(mongo_batch) > 0:
        t0 = time.time()
        mongo_db.readings.insert_many(mongo_batch)
        if mongo_alerts_batch:
            mongo_db.alerts.insert_many(mongo_alerts_batch)
        mongo_insert_time += (time.time() - t0)
        
    print(f"Generated {NUM_READINGS} readings and {len(alerts)} alerts.")
    
    if cassandra_session:
        cassandra_throughput = NUM_READINGS / cassandra_insert_time if cassandra_insert_time > 0 else 0
        print(f"Cassandra Total Insert Time: {cassandra_insert_time:.2f} seconds")
        print(f"Cassandra Throughput: {cassandra_throughput:.2f} records/sec")
        cassandra_session.execute(
            "INSERT INTO performance_metrics (test_id, test_name, timestamp, records_inserted, time_taken, throughput) VALUES (%s, %s, %s, %s, %s, %s)",
            (uuid.uuid4(), 'Cassandra Insert', datetime.now(), NUM_READINGS, cassandra_insert_time, cassandra_throughput)
        )
        
    if mongo_db is not None:
        mongo_throughput = NUM_READINGS / mongo_insert_time if mongo_insert_time > 0 else 0
        print(f"MongoDB Total Insert Time: {mongo_insert_time:.2f} seconds")
        print(f"MongoDB Throughput: {mongo_throughput:.2f} records/sec")
        
        # Insert MongoDB performance metric into Cassandra (as per the prompt to store in `performance_metrics`)
        if cassandra_session:
            cassandra_session.execute(
                "INSERT INTO performance_metrics (test_id, test_name, timestamp, records_inserted, time_taken, throughput) VALUES (%s, %s, %s, %s, %s, %s)",
                (uuid.uuid4(), 'MongoDB Insert', datetime.now(), NUM_READINGS, mongo_insert_time, mongo_throughput)
            )
        
    print("Data generation complete.")

if __name__ == '__main__':
    print("Starting Smart City Data Generation...")
    c_session = setup_cassandra()
    m_db = setup_mongodb()
    
    if not c_session and not m_db:
        print("WARNING: Neither database is running. Data will only be generated in memory.")
        
    generate_data(c_session, m_db)
    
    if c_session:
        run_consistency_tests(c_session)
