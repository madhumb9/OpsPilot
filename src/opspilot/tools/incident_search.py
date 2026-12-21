# Sample historical incidents for simulation only.

import re


SIMULATED_INCIDENTS = [
    {
        "incident_id": "INC001",
        "title": "VPN connection timeout",
        "category": "Network",
        "service": "Corporate VPN",
        "symptom": "Employees experienced VPN connection timeouts.",
        "resolution": "VPN service configuration was reviewed.",
    },
    {
        "incident_id": "INC002",
        "title": "Email login failure",
        "category": "Authentication",
        "service": "Corporate Email",
        "symptom": "Users could not log in to corporate email.",
        "resolution": "Authentication settings were corrected.",
    },
    {
        "incident_id": "INC003",
        "title": "VPN connectivity issue",
        "category": "Network",
        "service": "Corporate VPN",
        "symptom": "Employees could not access internal applications.",
        "resolution": "Network connectivity was investigated.",
    },
]

def search_similar_incidents(service_name: str, limit: int = 3) -> list[dict]:
    #normalize the service name 
    
    requested_service=" ".join(service_name.casefold().split())
    
    matching_incidents=[]
    
    for incident in SIMULATED_INCIDENTS:
        
        #normalize the service in stored in incident
        incident_service=" ".join(incident["service"].casefold().split())
        #match incidents only with same service name
        if incident_service == requested_service:
            matching_incidents.append(incident)
    return matching_incidents[:limit]