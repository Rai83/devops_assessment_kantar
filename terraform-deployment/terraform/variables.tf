variable "location" {
  type        = string
  description = "Azure region for resources"
  default     = "eastus"
}

variable "environment" {
  type        = string
  description = "Environment name"
  default     = "dev"
}

variable "app_name" {
  type        = string
  description = "Application name"
  default     = "mywebapp"
}

variable "vnet_cidr" {
  type        = string
  description = "CIDR block for the virtual network"
  default     = "10.0.0.0/16"
}

variable "app_subnet_cidr" {
  type        = string
  description = "CIDR block for the application subnet"
  default     = "10.0.1.0/24"
}

variable "db_subnet_cidr" {
  type        = string
  description = "CIDR block for the database subnet"
  default     = "10.0.2.0/24"
}

variable "function_storage_account_name" {
  type        = string
  description = "Name of the storage account for the function app"
  default     = "funcstorageacct"
}

variable "resource_group_name" {
  type        = string
  description = "Name of the resource group"
}
