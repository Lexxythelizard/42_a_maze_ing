# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: lenivorb <lenivorb@student.42berlin.d      +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2027/01/01 16:30:00 by lenivorb          #+#    #+#              #
#    Updated: 2027/01/01 16:30:00 by lenivorb         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

# ------------------------- Program -------------------------

NAME			=	a_maze_ing.py

# other config file: make run Config=my_config.txt

Config			=	config.txt

# ------------------------- Variables -------------------------

#  basics

Python			=	python3

Module			=	-m

Debugger		=	pdb

Tests			=	tests

#  tools, get installed into the virtual environment

Tools			=	flake8 \
					mypy \
					build

#  the flags are given by the subject

Mypy_Flags		=	--warn-return-any \
					--warn-unused-ignores \
					--ignore-missing-imports \
					--disallow-untyped-defs \
					--check-untyped-defs

Mypy_Strict		=	--strict

# ------------------------- Directories -------------------------

This_Dir		=	.

Venv_Dir		=	$(This_Dir)/.venv

# ------------------------- Files -------------------------

Venv_Python		=	$(Venv_Dir)/bin/python

# empty file, created after everything is installed

Installed		=	$(Venv_Dir)/.installed

Cache_Dirs		=	$(This_Dir)/.mypy_cache \
					$(This_Dir)/.pytest_cache

# leftovers of the build, the .whl has to stay in the repository

Build_Files		=	$(This_Dir)/build \
					$(This_Dir)/mazegen.egg-info \
					$(This_Dir)/mazegen-*.tar.gz

# ------------------------- Commands -------------------------

all: install

re: fclean all

install: $(Installed)

run:
	$(Python) $(This_Dir)/$(NAME) $(Config)

debug:
	$(Python) $(Module) $(Debugger) $(This_Dir)/$(NAME) $(Config)

test:
	$(Python) $(Module) $(Tests)

build: $(Installed)
	$(Venv_Python) $(Module) build --outdir $(This_Dir)

fclean: clean
	rm -rf $(Venv_Dir)

clean:
	find $(This_Dir) -path $(Venv_Dir) -prune -o \
	-type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf $(Cache_Dirs) $(Build_Files)

# for the norm

lint: $(Installed)
	$(Venv_Python) $(Module) flake8 $(This_Dir)
	$(Venv_Python) $(Module) mypy $(This_Dir) $(Mypy_Flags)

lint-strict: $(Installed)
	$(Venv_Python) $(Module) flake8 $(This_Dir)
	$(Venv_Python) $(Module) mypy $(This_Dir) $(Mypy_Strict)

# ------------------------- Virtual environment -------------------------

$(Installed):
	$(Python) $(Module) venv $(Venv_Dir)
	$(Venv_Python) $(Module) pip install $(Tools)
	touch $(Installed)

# ------------------------- PHONY -------------------------

.PHONY: \
	all \
	re \
	install \
	run \
	debug \
	test \
	build \
	fclean \
	clean \
	lint \
	lint-strict
