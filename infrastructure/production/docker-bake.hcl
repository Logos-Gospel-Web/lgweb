variable "REGISTRY" {
  default = "ghcr.io/logos-gospel-web"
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
  output   = ["type=image,push=true,push-by-digest=true,name=${REGISTRY}/lgweb-server"]
  cache-to = ["type=gha,mode=max,scope=lgweb-server${CACHE_SUFFIX}"]
}

target "main" {
  inherits = ["_common"]
  target   = "main"
  output   = ["type=image,push=true,push-by-digest=true,name=${REGISTRY}/lgweb-main"]
  cache-to = ["type=gha,mode=max,scope=lgweb-main${CACHE_SUFFIX}"]
}

target "cron" {
  inherits = ["_common"]
  target   = "cron"
  output   = ["type=image,push=true,push-by-digest=true,name=${REGISTRY}/lgweb-cron"]
  cache-to = ["type=gha,mode=max,scope=lgweb-cron${CACHE_SUFFIX}"]
}
