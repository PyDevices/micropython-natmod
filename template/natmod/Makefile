# Build mymodule as a native .mpy: make MPY_DIR=<micropython checkout> ARCH=x64
# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT

MPY_DIR ?= ../../micropython
ARCH ?= x64
MOD = mymodule
SRC = mod_mymodule.c
vpath mod_mymodule.c ../src
NATMOD_BINDING_OBJ = mod_mymodule.o
CFLAGS += -I../src

# The build kit, pinned to a tag and fetched on the first build. The workflow
# in .github/workflows/build.yml must name the same tag.
NATMOD_KIT_REF ?= v0.1.0
NATMOD_KIT_URL ?= https://github.com/PyDevices/micropython-natmod
NATMOD_DIR ?= $(CURDIR)/.natmod-$(NATMOD_KIT_REF)/natmod

$(NATMOD_DIR)/natmod.mk:
	git -c advice.detachedHead=false clone --quiet --depth 1 --branch $(NATMOD_KIT_REF) $(NATMOD_KIT_URL) $(dir $(NATMOD_DIR))

include $(NATMOD_DIR)/natmod.mk

# The fetch rule above comes first in this file, so name the default goal.
.DEFAULT_GOAL := all
