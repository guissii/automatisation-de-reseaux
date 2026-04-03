from flask import Flask, render_template, jsonify, request
from api import BASE_URL, get_request, post_request, put_request, delete_request
import urllib3
import json
import os
from datetime import datetime

app = Flask(__name__)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

VLAN_URL = f"{BASE_URL}/Cisco-IOS-XE-native:native/vlan"
HISTORY_FILE = 'history.json'

def log_action(action, vlan_id, vlan_name, status):
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "vlan_id": vlan_id,
        "vlan_name": vlan_name,
        "status": status
    }
    
    logs = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                logs = json.load(f)
        except:
            logs = []
            
    logs.insert(0, log_entry) # Ajouter au début (le plus récent)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(logs[:50], f, indent=4) # Garder les 50 derniers

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/vlans', methods=['GET'])
def get_vlans():
    try:
        reponse = get_request(VLAN_URL)
        if reponse is None:
            return jsonify({"error": "Impossible de récupérer les VLANs"}), 500
        
        vlan_data = reponse.get("Cisco-IOS-XE-native:vlan", {})
        vlan_list = vlan_data.get("Cisco-IOS-XE-vlan:vlan-list", [])
        return jsonify(vlan_list)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/vlans', methods=['POST'])
def create_vlan():
    data_in = request.json
    vlan_id = data_in.get('id')
    vlan_name = data_in.get('name')
    
    payload = {
        "Cisco-IOS-XE-vlan:vlan-list": [
            {
                "id": int(vlan_id),
                "name": vlan_name
            }
        ]
    }
    
    reponse = post_request(VLAN_URL, payload)
    if reponse is None:
        log_action("Création", vlan_id, vlan_name, "Échec")
        return jsonify({"error": "Échec de création"}), 500
    
    log_action("Création", vlan_id, vlan_name, "Succès (201)")
    return jsonify({"success": f"VLAN {vlan_id} créé avec succès"}), 201

@app.route('/api/vlans/<vlan_id>', methods=['PUT'])
def update_vlan(vlan_id):
    data_in = request.json
    vlan_name = data_in.get('name')
    
    payload = {
        "Cisco-IOS-XE-vlan:vlan-list": [
            {
                "id": int(vlan_id),
                "name": vlan_name
            }
        ]
    }
    
    reponse = put_request(f"{VLAN_URL}/vlan-list={vlan_id}", payload)
    if reponse is None:
        log_action("Modification", vlan_id, vlan_name, "Échec")
        return jsonify({"error": "Échec de modification"}), 500
    
    log_action("Modification", vlan_id, vlan_name, "Succès")
    return jsonify({"success": f"VLAN {vlan_id} modifié avec succès"})

@app.route('/api/vlans/<vlan_id>', methods=['DELETE'])
def delete_vlan(vlan_id):
    print(f"📡 Requête DELETE reçue pour le VLAN : {vlan_id}")
    reponse = delete_request(f"{VLAN_URL}/vlan-list={vlan_id}")
    if reponse is None:
        log_action("Suppression", vlan_id, "---", "Échec")
        return jsonify({"error": "Échec de suppression"}), 500
    
    log_action("Suppression", vlan_id, "---", "Succès")
    return jsonify({"success": f"VLAN {vlan_id} supprimé avec succès"})

@app.route('/api/history', methods=['GET'])
def get_history():
    if not os.path.exists(HISTORY_FILE):
        return jsonify([])
    with open(HISTORY_FILE, 'r') as f:
        logs = json.load(f)
    return jsonify(logs)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
