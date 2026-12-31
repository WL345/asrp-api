# ASRP API

A custom backend API developed for ASRP Bot V1, an ER:LC (Emergency Response: Liberty County) Discord bot originally built using BotGhost.

The project was created to extend the bot beyond the functionality available through BotGhost, providing a way to implement custom backend logic and integrations.

## Purpose

BotGhost provided a convenient starting point for building the original ASRP Bot, but its limited functionality made it difficult to implement certain features.

This project served as a separate backend, allowing functionality to be developed independently of the BotGhost platform and accessed through custom API requests.

## Features

- **Custom API endpoints:** Provides additional backend functionality beyond BotGhost's built-in capabilities.
- **Bot integration:** Designed to work alongside ASRP Bot V1, extending its functionality through external requests.
- **Independent backend:** Keeps custom logic separate from the Discord bot's primary configuration and command system.
- **Extensibility:** Provides a foundation for implementing functionality that would otherwise be difficult or impossible to achieve directly through BotGhost.

## Background

This project was developed as part of the original ASRP Bot ecosystem.

Rather than abandoning BotGhost entirely when its limitations became apparent, the approach was to build a separate API that could handle additional functionality while allowing the existing bot to continue operating.

This effectively separated the bot's Discord-facing functionality from the custom backend logic supporting it.

## Project Structure

The repository contains the `Custom API` directory, which houses the backend implementation.

## Status

This project was developed specifically for ASRP Bot V1. It represents an earlier stage of the bot's development, before its functionality was moved toward a more independently implemented system.

