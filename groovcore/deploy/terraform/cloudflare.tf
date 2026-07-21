# Groovcore edge — Cloudflare DNS as code (IaC companion to the /edge module).
# Usage:
#   export CLOUDFLARE_API_TOKEN=<token>   # NEVER commit it
#   terraform init && terraform plan
terraform {
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 4.0"
    }
  }
}

variable "zone_id" {
  description = "Cloudflare zone id for xai-cloud.com"
  type        = string
  default     = "b81e3c2226ed1c0cc8eccf6296908b5b"
}

variable "groovcore_origin" {
  description = "Origin host for the Groovcore API"
  type        = string
  default     = "groovcore.fly.dev"
}

resource "cloudflare_record" "groovcore_api" {
  zone_id = var.zone_id
  name    = "api"
  type    = "CNAME"
  content = var.groovcore_origin
  proxied = true
  comment = "GROOVCORE — nothing bypasses it. Managed by Terraform."
}
