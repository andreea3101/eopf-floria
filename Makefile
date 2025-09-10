# Variables
IMAGE_NAME_ADDITIONAL=additional_calculations_image
IMAGE_NAME_INFERENCE=inference_ml_image
IMAGE_NAME_SELECT_TILES=select_tiles_image
DOCKERFILES_DIR=Docker_files
REGISTRY=artifactory.thalesdigital.io/private-docker-aes-datavalo/floria

# Build images
.PHONY: build
build: build-additional-calculations build-inference-ml build-select-tiles

build-additional-calculations:
	docker build -t $(IMAGE_NAME_ADDITIONAL) $(DOCKERFILES_DIR)/additional_calculations

build-inference-ml:
	docker build -t $(IMAGE_NAME_INFERENCE) $(DOCKERFILES_DIR)/inference_ml

build-select-tiles:
	docker build -t $(IMAGE_NAME_SELECT_TILES) $(DOCKERFILES_DIR)/select_tiles

# Tag images
.PHONY: tag
tag: tag-additional-calculations tag-inference-ml tag-select-tiles

tag-additional-calculations:
	docker tag $(IMAGE_NAME_ADDITIONAL) $(REGISTRY)/$(IMAGE_NAME_ADDITIONAL)

tag-inference-ml:
	docker tag $(IMAGE_NAME_INFERENCE) $(REGISTRY)/$(IMAGE_NAME_INFERENCE)

tag-select-tiles:
	docker tag $(IMAGE_NAME_SELECT_TILES) $(REGISTRY)/$(IMAGE_NAME_SELECT_TILES)

# Push images to registry
.PHONY: push
push: push-additional-calculations push-inference-ml push-select-tiles

push-additional-calculations:
	docker push $(REGISTRY)/$(IMAGE_NAME_ADDITIONAL)

push-inference-ml:
	docker push $(REGISTRY)/$(IMAGE_NAME_INFERENCE)

push-select-tiles:
	docker push $(REGISTRY)/$(IMAGE_NAME_SELECT_TILES)

# All command
.PHONY: all
all: build tag push

# Clean images
.PHONY: clean
clean:
	docker rmi $(IMAGE_NAME_ADDITIONAL) $(IMAGE_NAME_INFERENCE) $(IMAGE_NAME_SELECT_TILES) || true