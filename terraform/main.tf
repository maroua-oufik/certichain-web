# main.tf : un namespace « staging » et sa configuration, décrits en Terraform

# --- 1. Les outils dont Terraform a besoin ---
terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"   # le « provider » qui sait parler à Kubernetes
      version = ">= 2.30"
    }
  }
}

# --- 2. Le cluster visé : le cluster kind de la partie 1 ---
provider "kubernetes" {
  config_path    = "~/.kube/config"      # le fichier où kubectl range ses accès
  config_context = "kind-certichain"     # le contexte créé par kind
}

# --- 3. Les valeurs réglables ---
variable "ecole" {
  description = "Nom de l'école émettrice"
  type        = string
  default     = "YaneCode Academy"
}

variable "url_verification" {
  description = "Adresse publique de la page de vérification"
  type        = string
  default     = "http://localhost:8080/verifier"
}

# --- 4. Les ressources à créer ---
resource "kubernetes_namespace_v1" "staging" {
  metadata {
    name = "staging"
  }
}

resource "kubernetes_config_map_v1" "certichain" {
  metadata {
    name      = "certichain-config"
    namespace = kubernetes_namespace_v1.staging.metadata[0].name   # dépend du namespace ci-dessus
  }
  data = {
    ECOLE            = var.ecole
    URL_VERIFICATION = var.url_verification
  }
}

# --- 5. Ce que Terraform affiche à la fin ---
output "namespace" {
  value = kubernetes_namespace_v1.staging.metadata[0].name
}
