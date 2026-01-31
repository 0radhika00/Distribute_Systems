import grpc
import document_pb2
import document_pb2_grpc
import asyncio
import os
import sys
import aioconsole  # Added for non-blocking input handling

DOCUMENT_FILE = 'document.txt'

async def document_update_listener(stub, client_id, client_type, update_event):
    try:
        async for response in stub.ListenForUpdates(document_pb2.ListenRequest(client_id=client_id, client_type=client_type)):
            document = response.content
            with open(DOCUMENT_FILE, 'w') as f:
                f.write(document)
            update_event.set()  
    except grpc.aio.AioRpcError as e:
        print(f"Error in receiving updates: {e.details()}")

def clear_screen():
   
    os.system('cls' if os.name == 'nt' else 'clear')

def display_document():
    
    clear_screen()
    print("\n===== Document Viewer =====\n")
    if os.path.exists(DOCUMENT_FILE):
        with open(DOCUMENT_FILE, 'r') as f:
            print(f.read())
    else:
        print("(Document is empty)")

async def handle_user_input(stub, client_id):
  
    while True:
        
        action = await aioconsole.ainput("\nPress 'a' to Add, 'u' to Update, 'd' to Delete, 'q' to Quit: ")
        action = action.strip().lower()

        if action == 'q': 
            break
        elif action == 'a':  
            new_text = await aioconsole.ainput("Enter new content: ")
            response = await stub.Add(document_pb2.AddRequest(new_content=new_text, client_ID=client_id))
            document = response.updated_content
            with open(DOCUMENT_FILE, 'w') as f:
                f.write(document)
            display_document()
        elif action == 'u':  
            position = int(await aioconsole.ainput("Enter position to insert text: "))
            new_text = await aioconsole.ainput("Enter new content: ")
            response = await stub.Update(document_pb2.UpdateRequest(new_content=new_text, position=position, client_ID=client_id))
            document = response.updated_content
            with open(DOCUMENT_FILE, 'w') as f:
                f.write(document)
            display_document()
        elif action == 'd': 
            start = int(await aioconsole.ainput("Enter start position to delete text: "))
            end = int(await aioconsole.ainput("Enter end position to delete text: "))
            response = await stub.Delete(document_pb2.DeleteRequest(start_position=start, end_position=end, client_ID=client_id))
            document = response.updated_content
            with open(DOCUMENT_FILE, 'w') as f:
                f.write(document)
            display_document()

async def run():
    async with grpc.aio.insecure_channel('localhost:50051') as channel:
        stub = document_pb2_grpc.DocumentStub(channel)

        client_id = await aioconsole.ainput("Enter your client ID: ")
        client_type = await aioconsole.ainput("Enter client type (e.g., 'editor', 'viewer'): ")

        response = await stub.GetDocument(document_pb2.EmptyRequest())
        document = response.content
        with open(DOCUMENT_FILE, 'w') as f:
            f.write(document)

        
        display_document()

        update_event = asyncio.Event()

        listener_task = asyncio.create_task(document_update_listener(stub, client_id, client_type, update_event))

        async def timed_refresh():
            while True:
                await asyncio.sleep(1) 
                if update_event.is_set():
                    display_document()  
                    update_event.clear()  

        refresh_task = asyncio.create_task(timed_refresh())

        await handle_user_input(stub, client_id)

        listener_task.cancel()
        refresh_task.cancel()

if __name__ == '__main__':
    asyncio.run(run())
