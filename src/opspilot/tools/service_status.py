# Sample service-status records for simulation only.
# These are not connected to real IT infrastructure.

SIMULATED_SERVICE_STATUS = {
    "corporate vpn": {
        "status": "Degraded",
        "observation": "The simulated VPN service is responding slowly.",
    },
    "corporate email": {
        "status": "Operational",
        "observation": "The simulated email service is operating normally.",
    },
    "customer database": {
        "status": "Operational",
        "observation": "The simulated database service is operating normally.",
    },
}
def check_service_status(service_name:str):
    
    #normalize the service name for matching
    service_key=service_name.strip().lower()
    
    #look for the service in our simulated records
    service_data=SIMULATED_SERVICE_STATUS.get(service_key)
    
    #handle services that are not in our records
    if service_data is None:
        return {
            "service": service_name,
            "status": "Unknown",
            "observation": "No simulated status record is available for this service.",
            "source": "Simulated service-status tool",
            "simulated": True,
        }
        
    #return simulated diagnostic result
    return {
        "service": service_name,
        "status": service_data["status"],
        "observation": service_data["observation"],
        "source": "Simulated service-status tool",
        "simulated": True,
        
    }