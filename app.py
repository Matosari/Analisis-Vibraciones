from flask import Flask, render_template, request, jsonify
import math
import random

app = Flask(__name__)

def generate_timestamps(n, dt=0.01):
    return [round(i*dt, 3) for i in range(n)]

def generate_reposo(n=500):
    # señales pequeñas (ruido)
    t = generate_timestamps(n)
    accel = {
        "x": [round(random.uniform(-0.02, 0.02), 5) for _ in range(n)],
        "y": [round(random.uniform(-0.02, 0.02), 5) for _ in range(n)],
        "z": [round(1.0 + random.uniform(-0.02, 0.02), 5) for _ in range(n)]
    }
    gyro = {
        "x": [round(random.uniform(-0.5, 0.5), 4) for _ in range(n)],
        "y": [round(random.uniform(-0.5, 0.5), 4) for _ in range(n)],
        "z": [round(random.uniform(-0.5, 0.5), 4) for _ in range(n)]
    }
    return {"t": t, "accel": accel, "gyro": gyro}

def generate_normal(n=500):
    t = generate_timestamps(n)
    accel = {"x": [], "y": [], "z": []}
    gyro = {"x": [], "y": [], "z": []}
    for i,ti in enumerate(t):
        accel["x"].append(round(0.2*math.sin(2*math.pi*5*ti) + random.uniform(-0.05,0.05),5))
        accel["y"].append(round(0.15*math.sin(2*math.pi*7*ti + 0.5) + random.uniform(-0.05,0.05),5))
        accel["z"].append(round(1.0 + 0.1*math.sin(2*math.pi*3*ti) + random.uniform(-0.05,0.05),5))
        gyro["x"].append(round(5.0*math.sin(2*math.pi*5*ti) + random.uniform(-0.8,0.8),3))
        gyro["y"].append(round(3.0*math.sin(2*math.pi*6*ti) + random.uniform(-0.8,0.8),3))
        gyro["z"].append(round(2.0*math.sin(2*math.pi*4*ti) + random.uniform(-0.8,0.8),3))
    return {"t": t, "accel": accel, "gyro": gyro}

def generate_falla(n=500):
    # falla: picos y componente de alta frecuencia
    t = generate_timestamps(n)
    accel = {"x": [], "y": [], "z": []}
    gyro = {"x": [], "y": [], "z": []}
    for i,ti in enumerate(t):
        # base + altos picos aleatorios
        base_x = 0.2*math.sin(2*math.pi*5*ti) + random.uniform(-0.05,0.05)
        base_y = 0.15*math.sin(2*math.pi*7*ti + 0.3) + random.uniform(-0.05,0.05)
        base_z = 1.0 + 0.12*math.sin(2*math.pi*9*ti) + random.uniform(-0.06,0.06)
        # inyectar picos ocasionales
        if random.random() < 0.01:
            base_x += random.choice([0.8, -0.8])
        if random.random() < 0.012:
            base_y += random.choice([1.0, -1.0])
        if random.random() < 0.008:
            base_z += random.choice([1.2, -1.2])
        accel["x"].append(round(base_x,5))
        accel["y"].append(round(base_y,5))
        accel["z"].append(round(base_z,5))

        gyro["x"].append(round(8.0*math.sin(2*math.pi*20*ti) + random.uniform(-2.0,2.0),3))
        gyro["y"].append(round(6.0*math.sin(2*math.pi*18*ti) + random.uniform(-2.0,2.0),3))
        gyro["z"].append(round(4.0*math.sin(2*math.pi*22*ti) + random.uniform(-2.0,2.0),3))
    return {"t": t, "accel": accel, "gyro": gyro}

DATA_GENERATORS = {
    "reposo": generate_reposo,
    "normal": generate_normal,
    "falla": generate_falla
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/data")
def data():
    # estado: reposo | normal | falla (default reposo)
    estado = request.args.get("estado", "reposo").lower()
    if estado not in DATA_GENERATORS:
        estado = "reposo"
    payload = DATA_GENERATORS[estado]()
    return jsonify({"estado": estado, "payload": payload})

if __name__ == "__main__":
    app.run(debug=True)
