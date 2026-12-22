## image
MEANS: A read-only package with a program and all the files it needs to run.
ALSO: images
LESSON: 1

## container
MEANS: A running (or stopped) copy started from an image, with its own small space for changes.
ALSO: containers
LESSON: 1

## layer
MEANS: The set of file changes made by one build step. An image is a stack of them.
ALSO: layers
LESSON: 1

## Dockerfile
MEANS: A text file with the steps to build an image, one instruction per line.
LESSON: 1

## build cache
MEANS: Results of earlier build steps that Docker reuses when nothing they depend on has changed.
ALSO: cache
LESSON: 1

## volume
MEANS: Storage that Docker keeps outside the container, so it stays when the container is deleted.
ALSO: volumes
LESSON: 1
