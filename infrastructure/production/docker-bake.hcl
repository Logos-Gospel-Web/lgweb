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
  cache-from = ["type=gha,scope=lgweb"]
}

# server has the widest dependency graph (compiler + preprocessor + base), so it
# is the only target that exports the shared cache. Exporting from every target
# would make them overwrite each other, since the gha backend stores one cache
# entry per scope, and would multiply cache storage.
target "server" {
  inherits = ["_common"]
  target   = "server"
  tags     = ["${REGISTRY}/lgweb-server:${IMAGE_TAG}"]
  cache-to = ["type=gha,mode=max,scope=lgweb"]
}

target "main" {
  inherits = ["_common"]
  target   = "main"
  tags     = ["${REGISTRY}/lgweb-main:${IMAGE_TAG}"]
}

target "cron" {
  inherits = ["_common"]
  target   = "cron"
  tags     = ["${REGISTRY}/lgweb-cron:${IMAGE_TAG}"]
}
