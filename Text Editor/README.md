# Collaborative Document Editing System using gRPC

This project implements a collaborative document editing system using asynchronous gRPC. It allows multiple clients to interact with a shared document by adding, updating, or deleting content in real-time. The server syncs changes between clients and logs all modifications.

## Features

- **Collaborative Editing**: Multiple clients can simultaneously edit a document, with changes automatically synced between them.
- **Add, Update, and Delete Operations**: Clients can add new content, update existing content at specified positions, or delete content within specified ranges.
- **Logging**: All changes made by the clients are logged to a `logging.txt` file.
- **Real-Time Sync**: Changes made by one client are broadcasted to all other connected clients using gRPC streaming.
- **Error Handling**: Graceful handling of errors, such as invalid arguments, position errors, and gRPC connectivity issues.

## Components

### 1. Server
The server manages the shared document, handles client requests for adding, updating, or deleting content, and broadcasts changes to all connected clients. It also logs each client's changes.

- **gRPC Methods**:
  - `GetDocument`: Fetches the current content of the document.
  - `Add`: Appends new content to the document.
  - `Update`: Updates the document at a specific position.
  - `Delete`: Deletes content between specified start and end positions.
  - `ListenForUpdates`: A bidirectional streaming method to send updates to clients whenever the document is changed by any client.

### 2. Clients
Clients provide an interface for users to interact with the document. The client displays the current document content and allows users to add, update, or delete text. The interface is implemented using the `curses` library to support terminal-based editing.

- **Client-Side Workflow**:
  1. Fetch the current document from the server.
  2. Listen for real-time updates from the server.
  3. Add, update, or delete text and send the changes to the server.
  4. Automatically refresh the displayed document when any client makes changes.
  5. Press enter again for getting prompt for add,update,delete

### 3. Logging
All client actions (add, update, delete) are logged to a file (`logging.txt`). This helps keep a record of changes made by each client, including their client ID and the content they added/modified/deleted.

## Setup and Usage

### Prerequisites

- Python 3.7+
- `grpcio` and `grpcio-tools` libraries for gRPC
- `curses` library (for terminal-based client UI)

### Installation


1. Install dependencies:

   ```bash
   pip install grpcio grpcio-tools

2. Generate Python code from .proto file:

   ```bash
   python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. document.proto


### Running Server

   ```bash
   python server.py


### Running Server

   ```bash
   python client.py

### Known Quirks

1. Non-Transactional Updates: Changes from clients are applied sequentially. 
However, if multiple clients update the same portion of the document at the same time, 
there might be race conditions, and the last update to be processed will take effect.


2. Terminal-Based UI: The client uses the curses library to provide a basic text editor interface in the terminal. This can limit the usability in some terminal emulators and may not support advanced editing features.
