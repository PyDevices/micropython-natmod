# Build hello as a native .mpy: make MPY_DIR=<micropython checkout> ARCH=x64
# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT

MPY_DIR ?= ../../micropython
ARCH ?= x64
MOD = hello
SRC = hello.c
# The source the release evidence is checked against.
NATMOD_BINDING_OBJ = hello.o

# This example lives beside the kit. In your own module, copy ../../template
# instead: its Makefile fetches a pinned version of the kit.
NATMOD_DIR ?= ../../natmod
include $(NATMOD_DIR)/natmod.mk
