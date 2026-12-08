variable "REGISTRY" {
  default = "ghcr.io/logos-gospel-web"
}

variable "IMAGE_TAG" {
  default = "latest"
}

variable "NAV_THRESHOLD" {
  default = ""
}

variable "CACHE_SUFFIX" {
  default = ""
}

group "default" {
  targets = ["server", "main", "cron"]
}

target "_common" {
  context    = "."
  dockerfile = "infrastructure/production/Dockerfile"
  platforms  = ["linux/amd64", "linux/arm64"]
  args = {
    NAV_THRESHOLD = NAV_THRESHOLD
  }
  cache-from = [
    "type=gha,scope=lgweb-server${CACHE_SUFFIX}",
    "type=gha,scope=lgweb-main${CACHE_SUFFIX}",
    "type=gha,scope=lgweb-cron${CACHE_SUFFIX}",
  ]
}

target "server" {
  inherits = ["_common"]
  target   = "server"
  tags     = ["${REGISTRY}/lgweb-server:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb-server${CACHE_SUFFIX}"]
}

target "main" {
  inherits = ["_common"]
  target   = "main"
  tags     = ["${REGISTRY}/lgweb-main:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb-main${CACHE_SUFFIX}"]
}

target "cron" {
  inherits = ["_common"]
  target   = "cron"
  tags     = ["${REGISTRY}/lgweb-cron:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb-cron${CACHE_SUFFIX}"]
}
