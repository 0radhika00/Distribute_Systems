import grpc
import document_pb2
import document_pb2_grpc
import asyncio
import logging

logging.basicConfig(filename='logging.txt', level=logging.INFO)

DOCUMENT_FILE = 'document.txt'

class Document:
    def __init__(self):
        
        self.load_document()
        self.clients = []  
        self.lock = asyncio.Lock()  

    def load_document(self):
        try:
            with open(DOCUMENT_FILE, 'r') as f:
                self.document_content = f.read()
        except FileNotFoundError:
            self.document_content = ""

    def save_document(self):
        with open(DOCUMENT_FILE, 'w') as f:
            f.write(self.document_content)

    async def GetDocument(self, request, context):
        return document_pb2.DocumentResponse(content=self.document_content)

    async def Add(self, request, context):
        async with self.lock:
            # Add new content to the document
            self.document_content += "\n" + request.new_content
            logging.info(f"Client: {request.client_ID} Add: {request.new_content}")
            self.save_document()
            await self.notify_clients()
        return document_pb2.AddResponse(updated_content=self.document_content)

    async def Update(self, request, context):
        async with self.lock:
            pos = request.position
            new_content = request.new_content

            if pos < 0 or pos > len(self.document_content):
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details('Invalid position for update.')
                return document_pb2.UpdateResponse()

            self.document_content = self.document_content[:pos] + new_content + self.document_content[pos:]
            logging.info(f"Client: {request.client_ID} Update: {request.new_content}")
            self.save_document()
            await self.notify_clients()
        return document_pb2.UpdateResponse(updated_content=self.document_content)

    async def Delete(self, request, context):
        async with self.lock:
            start_pos = request.start_position
            end_pos = request.end_position

            if start_pos < 0 or end_pos > len(self.document_content) or start_pos > end_pos:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details('Invalid range for delete.')
                return document_pb2.DeleteResponse()

            deleted_content = self.document_content[start_pos:end_pos]
            self.document_content = self.document_content[:start_pos] + self.document_content[end_pos:]
            logging.info(f"Client: {request.client_ID} Delete: {deleted_content}")
            self.save_document()
            await self.notify_clients()
        return document_pb2.DeleteResponse(updated_content=self.document_content)

    async def ListenForUpdates(self, request, context):
        client_queue = asyncio.Queue()
        self.clients.append(client_queue)

        try:
            while True:
                update = await client_queue.get()
                yield document_pb2.DocumentResponse(content=update)
        except asyncio.CancelledError:
            self.clients.remove(client_queue)

    async def notify_clients(self):
        for client_queue in self.clients:
            await client_queue.put(self.document_content)

async def serve():
    server = grpc.aio.server()
    document_pb2_grpc.add_DocumentServicer_to_server(Document(), server)
    server.add_insecure_port('[::]:50051')
    print("Starting server on port 50051...")
    await server.start()
    await server.wait_for_termination()

if __name__ == '__main__':
    asyncio.run(serve())
