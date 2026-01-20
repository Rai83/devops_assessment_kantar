#!/usr/bin/env python3
import os
import sys
import argparse
import json
import subprocess
import requests

from azure.identity import DefaultAzureCredential
from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.network import NetworkManagementClient
from azure.mgmt.web import WebSiteManagementClient

subscription_id = '82899871-79d7-484c-a776-a5bc78a8c6d5'

def validate_resource_group(resource_client, rg):
    try:
        rg_obj = resource_client.resource_groups.get(rg)
        if rg_obj and rg_obj.properties.provisioning_state and rg_obj.properties.provisioning_state == "Succeeded":
            print(f"✓ Grupo de recursos encontrado: {rg}")
            return True        
        else:
            print("✗ Grupo de recursos no existe")
            return False
    except Exception:
        print("✗ Grupo de recursos no existe")
        return False

def validate_vnet(network_client, rg, app_name):
    vnet_name = f"{app_name}-vnet"
    try:
        vnet = network_client.virtual_networks.get(rg, vnet_name)
        if vnet and vnet.address_space:
            addr_prefixes = vnet.address_space.address_prefixes
            if addr_prefixes and addr_prefixes[0] == "10.0.0.0/16":
                print(f"✓ VNet encontrada: {vnet_name} (10.0.0.0/16)")
                return True
        print("✗ VNet no existe o CIDR incorrecto")
        return False
    except Exception:
        print("✗ VNet no existe o CIDR incorrecto")
        return False

def validate_subnet_app(network_client, rg, app_name):
    try:
        subnet = network_client.subnets.get(rg, f"{app_name}-vnet", "app-subnet")
        prefix = getattr(subnet, "address_prefix", None) or getattr(subnet, "addressPrefix", None)
        if prefix == "10.0.1.0/24":
            print("✓ Subnet app: 10.0.1.0/24")
            return True
        else:
            print("✗ Subnet app: CIDR incorrecto")
            return False
    except Exception:
        print("✗ Subnet app: CIDR incorrecto")
        return False

def validate_subnet_db(network_client, rg, app_name):
    try:
        subnet = network_client.subnets.get(rg, f"{app_name}-vnet", "db-subnet")
        prefix = getattr(subnet, "address_prefix", None) or getattr(subnet, "addressPrefix", None)
        if prefix == "10.0.2.0/24":
            print("✓ Subnet DB: 10.0.2.0/24")
            return True
        else:
            print("✗ Subnet DB: CIDR incorrecto")
            return False
    except Exception:
        print("✗ Subnet DB: CIDR incorrecto")
        return False

def validate_nsg_rules(network_client, rg, app_name):
    nsg_name = f"{app_name}-nsg"
    required_ports = {"80", "443", "22", "3306"}
    try:
        nsg = network_client.network_security_groups.get(rg, nsg_name)
        rules = getattr(nsg, "security_rules", None) or []
        # Count rules and collect destination ports
        ports_found = set()
        for r in rules:
            # destination_port_range or destination_port_ranges
            dpr = getattr(r, "destination_port_range", None) or getattr(r, "destinationPortRange", None)
            dprs = getattr(r, "destination_port_ranges", None) or getattr(r, "destinationPortRanges", None)
            if dpr:
                ports_found.add(str(dpr))
            if dprs:
                for p in dprs:
                    ports_found.add(str(p))
        if len(rules) == 4 and required_ports.issubset(ports_found):
            print("✓ NSG con 4 reglas configuradas")
            return True
        else:
            print("✗ NSG sin las 4 reglas requeridas")
            return False
    except Exception:
        print("✗ NSG sin las 4 reglas requeridas")
        return False

def validate_webapp_running(web_client, rg, app_name):
    try:
        app = web_client.web_apps.get(rg, app_name)
        state = getattr(app, "state", None)
        if state == "Running":
            print("✓ Web App en estado: Running")
            return True
        else:
            print("✗ Web App no está en estado Running")
            return False
    except Exception:
        print("✗ Web App no está en estado Running")
        return False

def validate_functionapp_running(web_client, rg, function_name):
    try:
        # Function Apps are represented as web apps in the SDK
        func = web_client.web_apps.get(rg, function_name)
        state = getattr(func, "state", None)
        if state == "Running":
            print("✓ Function App en estado: Running")
            return True
        else:
            print("✗ Function App no está en estado Running")
            return False
    except Exception:
        print("✗ Function App no está en estado Running")
        return False

def validate_function_http_test(web_client, rg, function_name):
    try:
        # Get defaultHostName
        func = web_client.web_apps.get(rg, function_name)
        host = getattr(func, "default_host_name", None) or getattr(func, "defaultHostName", None)
        if not host:
            print("✗ HTTP test a Function App: falló")
            return False
        url = f"https://{host}/api/HttpTrigger"
        payload = {"name": "test", "message": "validation"}
        headers = {"Content-Type": "application/json"}
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        if resp.status_code == 200:
            try:
                j = resp.json()
                if "processed_message" in j:
                    print("✓ HTTP test a Function App: exitoso")
                    return True
                else:
                    print("✗ HTTP test a Function App: falló")
                    return False
            except ValueError:
                print("✗ HTTP test a Function App: falló")
                return False
        else:
            print("✗ HTTP test a Function App: falló")
            return False
    except Exception:
        print("✗ HTTP test a Function App: falló")
        return False

def main():
    parser = argparse.ArgumentParser(description="Validate Azure infra using Azure SDK")
    parser.add_argument("--resource-group", required=True, help="Resource group name")
    parser.add_argument("--app-name", required=True, help="App base name")
    parser.add_argument("--function-name", required=True, help="Function App name")
    args = parser.parse_args()

    

    credential = DefaultAzureCredential()
    resource_client = ResourceManagementClient(credential, subscription_id)
    network_client = NetworkManagementClient(credential, subscription_id)
    web_client = WebSiteManagementClient(credential, subscription_id)

    results = []

    print("====== REPORTE DE VALIDACIÓN ======")
    results.append(validate_resource_group(resource_client, args.resource_group))
    results.append(validate_vnet(network_client, args.resource_group, args.app_name))
    results.append(validate_subnet_app(network_client, args.resource_group, args.app_name))
    results.append(validate_subnet_db(network_client, args.resource_group, args.app_name))
    results.append(validate_nsg_rules(network_client, args.resource_group, args.app_name))
    results.append(validate_webapp_running(web_client, args.resource_group, args.app_name))
    results.append(validate_functionapp_running(web_client, args.resource_group, args.function_name))
    results.append(validate_function_http_test(web_client, args.resource_group, args.function_name))

    passed = sum(1 for r in results if r)
    failed = len(results) - passed

    print("====== RESUMEN ======")
    print(f"Pasadas: {passed}/{len(results)}")
    print(f"Fallidas: {failed}/{len(results)}")

    if failed == 0:
        sys.exit(0)
    else:
        sys.exit(1)

def list_provisioning_groups():
    credential = DefaultAzureCredential()
    resource_client = ResourceManagementClient(credential, subscription_id)
    groups = resource_client.resource_groups
    for g in groups.list():
        print(f"Resource Group: {g.name} - Location: {g.location} - ")
    
def list_vnets():
    credential = DefaultAzureCredential()
    network_client = NetworkManagementClient(credential, subscription_id)
    nws = network_client.virtual_networks
    for nw in nws.list('webapp-dev-rg'):
        print(f"VNet: {nw.name} - Location: {nw.location} - ")
    
if __name__ == "__main__":
    main()