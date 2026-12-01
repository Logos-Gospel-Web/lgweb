variable "REGISTRY" {
  default = "ghcr.io/logos-gospel-web"
}

variable "IMAGE_TAG" {
  default = "latest"
}

variable "NAV_THRESHOLD" {
  default = ""
}

group "default" {
  targets = ["server", "main", "cron"]
}

target "_common" {
  context    = "."
  dockerfile = "infrastructure/production/Dockerfile"
  platforms  = ["linux/amd64"]
  args = {
    NAV_THRESHOLD = NAV_THRESHOLD
  }
  cache-from = [
    "type=gha,scope=lgweb-server",
    "type=gha,scope=lgweb-main",
    "type=gha,scope=lgweb-cron",
  ]
}

target "server" {
  inherits = ["_common"]
  target   = "server"
  tags     = ["${REGISTRY}/lgweb-server:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb-server"]
}

target "main" {
  inherits = ["_common"]
  target   = "main"
  tags     = ["${REGISTRY}/lgweb-main:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb-main"]
}

target "cron" {
  inherits = ["_common"]
  target   = "cron"
  tags     = ["${REGISTRY}/lgweb-cron:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb-cron"]
}
