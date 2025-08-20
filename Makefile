# Makefile for Snakes & Ladders project

CXX := g++
CXXFLAGS := -std=c++17 -Wall -O2 -w
TARGET := game
SRC := main.cpp

PYTHON := python3
BOARD_VISUAL := board_visual.py
MAKE_VIDEO := make_video.py
STATE_FILE := board_state.json
IMG_DIR := images
OUTPUT_FILE := output.txt
VIDEO_FILE := video.mp4

OS_NAME := $(shell uname -s)

.PHONY: all run visual video clean

all: $(TARGET)

$(TARGET): $(SRC)
	$(CXX) $(CXXFLAGS) -o $(TARGET) $(SRC)

run: $(TARGET)
	rm -rf $(IMG_DIR) && mkdir -p $(IMG_DIR)
ifeq ($(OS_NAME),Linux)
	if [ -d "venv" ]; then \
		echo "Activating virtual environment..."; \
		. venv/bin/activate && ./$(TARGET) | tee $(OUTPUT_FILE); \
	else \
		./$(TARGET) | tee $(OUTPUT_FILE); \
	fi
else
	./$(TARGET) | tee $(OUTPUT_FILE)
endif
	$(PYTHON) $(MAKE_VIDEO) $(IMG_DIR) $(VIDEO_FILE)

visual:
	$(PYTHON) $(BOARD_VISUAL) $(STATE_FILE)

video:
	$(PYTHON) $(MAKE_VIDEO) $(IMG_DIR) $(VIDEO_FILE)

clean:
	rm -f $(TARGET) $(STATE_FILE) $(OUTPUT_FILE) $(VIDEO_FILE)
	rm -rf $(IMG_DIR)
