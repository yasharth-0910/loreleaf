---
id: 1
title: Images, containers and layers
goal: Predict where a file ends up, and make a slow build fast by moving one line.
minutes: 35
terms: image, container, layer, Dockerfile, build cache, volume
---

"It works on my machine." Every programmer has said it. Your project needs Python 3.12, three libraries and a certain folder. Your friend has Python 3.9 and none of that. Docker's answer is simple: don't send the program, send the program **with its whole surroundings**.

```predict
Q: You start a container, save a file inside it, and delete the container. Then you start a new one from the same image. Is your file there?
A: No. The new container starts from the image, and your file was never in the image. This surprises almost everyone once, usually with a database.
```

## Recipe, frozen meal, plate

```picture A frozen meal
LIKE: The **Dockerfile** is the recipe. The **image** is the frozen meal you cook from it: sealed, the same every time, easy to ship. A **container** is a meal you heated and put on a plate. You can add salt to your plate. The meals still in the freezer don't change.
BREAKS: You eat a meal once. From one image you can start a hundred containers at the same time, and none of them uses it up.
```

```compare Image and container
Image | Container
What it is | A package on disk | A copy that runs, or has stopped
Can you change it? | No, it's read-only | Yes, in its own small space
Made by | `docker build` | `docker run`
How many | One | As many as you like
Close cousin in code | A class | An object of that class
```

## A stack of layers

An image isn't one big file. Each build step that changes files adds a **layer** on top of the ones before. Once made, a layer never changes. When a container starts, Docker puts one more on top, and that's the only one you can write to.

```layers What a running container is made of
Writable layer | Everything this container changes. Deleted together with it
COPY . /app | Your code
RUN pip install | The libraries
COPY requirements.txt | One small file
FROM python:3.12 | A small Linux with Python, itself several layers
```

To read a file, Docker looks from the top down and takes the first one it finds. If you "change" a file from the image, the new version goes in the writable layer and hides the old one. The image stays as it was.

```trace Two containers, one image
docker run --name one alpine sh -c 'echo hello > /note.txt'
docker diff one
docker run --rm alpine cat /note.txt
# The first container writes a file
@ 1
It goes into its own top layer.
image = unchanged
container one = /note.txt
# Ask Docker what changed
@ 2
`docker diff` lists the differences from the image. `A` means added.
output = A /note.txt
# A second container looks for the file
@ 3
It has the same image below, but a fresh, empty top layer.
container two = empty
output = No such file or directory
```

## Keeping data

If a container's changes die with it, where does a database go? In a **volume**: storage that Docker keeps next to the containers, not inside one.

```flow The same note, but in a volume
Container A | Writes `/data/note.txt`
Volume "notes" | Holds the file, outside both containers
Container A is deleted | The volume doesn't care
Container B | Reads `/data/note.txt` and finds it
```

```try
DO: Guess the output of the second and the last command first. Then run all of them, with Docker Desktop open.
RUN: docker run --name one alpine sh -c 'echo hello > /note.txt; cat /note.txt'
docker run --rm alpine cat /note.txt
docker run --rm -v notes:/data alpine sh -c 'echo hello > /data/note.txt'
docker run --rm -v notes:/data alpine cat /data/note.txt
docker rm one && docker volume rm notes
EXPECT: `hello`. Then an error that `/note.txt` doesn't exist. The third prints nothing. The fourth prints `hello`, although the container that wrote it is already gone.
WHY: `--rm` deletes a container as soon as it stops. `-v notes:/data` connects the volume "notes" to the folder `/data`. The last line cleans up.
```

## Why your build is slow

Docker remembers the result of every step. If a step and its inputs are the same as last time, it reuses the layer. That's the **build cache**. But as soon as one step has to run again, **every step after it** runs again too.

```worked
Q: This image takes long to build after every small code change. Why?
`FROM`, then `COPY . /app`, then `RUN pip install -r /app/requirements.txt`
STEPS: 1. You change one line in `main.py`
2. `COPY . /app` copies everything, so its input changed. It runs again
3. `pip install` comes after it, so it runs again too, though the libraries are the same
4. Fix: copy `requirements.txt` alone, install, and **then** copy the rest
YOURS: With the fixed order, which steps run again if you add a library to requirements.txt?
A: Copying requirements.txt, the install, and the last COPY. Only FROM is reused. That's right this time, because the libraries really changed.
```

I built both versions with a 5-second pause standing in for the install, changed one line of code, and built again:

```bars Second build after changing one line of code
Code copied before the install = 5.5 s | The install ran again
Code copied after the install = 0.3 s | The install came from the cache
```

```grid Which steps run again after a change in main.py
#slow order | FROM | !COPY everything | !install | -
#fast order | FROM | COPY requirements | install | !COPY everything
```

```warn Easy to get wrong
Deleting a file in a later step doesn't make the image smaller. The layer that added it is still underneath and still ships. The file is only hidden. For a password that's worse than wasted space: anyone with the image can dig it out of the old layer.
```

```deeper Same layer, stored once
A layer is stored under a fingerprint of its contents. Ten of your images built on the same Python base share those layers on disk, and a download skips the ones you already have. That's why the first pull of a base image is slow and the next image built on it arrives quickly. Git does the same trick with file contents.
```

## The same idea elsewhere

Order your steps from "rarely changes" to "always changes". You'll meet this rule in CI pipelines, in C++ builds (a one-line edit recompiles one file, a changed core header recompiles hundreds), and in web caching.

## Check yourself

```quiz
Q: A container writes to a file that came with the image. What happens?
- [ ] The image is updated, so new containers see the change
- [ ] Docker refuses, because files from the image are read-only
- [x] The new version goes in that container's own layer
- [ ] The file changes in all containers that are running now
WHY: The image can't change. The container keeps its own version on top, and only that container sees it.
```

```quiz
Q: Which order gives the fastest rebuild after a code change?
- [ ] Base, all code, install the libraries
- [x] Base, requirements file, install the libraries, all code
- [ ] All code, base, install the libraries
- [ ] Base, install the libraries, requirements file, all code
WHY: The code changes most, so it goes last. The last option can't work, because the install needs the requirements file first.
```

```open
Q: Your friend says: "My database container was updated and all data is gone." What happened, and what should they do next time?
A: Updating means deleting the old container and starting one from a newer image. The data was in the old container's writable layer, so it went too. Next time, mount a volume where the database keeps its files.
```

```open
Q: Why can you start 100 containers from a 1 GB image without needing 100 GB?
A: They all share the same read-only layers. Each container only adds its own writable layer, which starts almost empty.
```

```card
Q: Image and container, in one line?
A: The image is the read-only package, the container is a running copy with its own changes.
```

```card
Q: What happens to the steps after a changed build step?
A: They all run again, even if nothing about them changed.
```

```card
Q: Where should data live that must survive the container?
A: In a volume.
```

```say
Docker packs a program with everything it needs into an image. An image is a stack of read-only layers, one per build step. When you start a container, it gets a thin layer of its own on top, and that's gone when you delete it. So real data belongs in a volume. The layers also explain build speed: when one step changes, everything after it runs again. So you put the things that rarely change first and your code last.
```

```recap What to keep
- Dockerfile builds an image. An image starts containers.
- Images never change. A container's changes sit in its own layer and die with it.
- Data that matters goes in a volume.
- One changed step reruns all steps after it, so copy your code last.
- A file deleted in a later layer is hidden, not gone.
```
