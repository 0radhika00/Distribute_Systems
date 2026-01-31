import labyrinth_pb2
import grpc
import labyrinth_pb2_grpc
from concurrent import futures

def readFile(filepath):
    mat=[]
    with open(filepath,'r') as file:
        for line in file:
            mat.append([int(x) for x in line.strip().split()])
            # .append(l)
    return mat

class Labyrinth:
    def __init__(self,filepath):
        self.labyrinth = readFile(filepath)
        self.height = len(self.labyrinth)
        self.width = len(self.labyrinth[0])

        #default parameters
        self.playerScore=0
        self.healthPoints=3 
        self.currentPosition=labyrinth_pb2.Position(x=0,y=0)
        self.remainingSpells=3
    
    def GetLabyrinthInfo(self,request,context):
        return labyrinth_pb2.LabyrinthInfo(width=self.width,height=self.height)

    def GetPlayerStatus(self,request,context):
        return labyrinth_pb2.PlayerStatus(
            score=self.playerScore,
            health=self.healthPoints,
            current_position=self.currentPosition,
            remaining_spells=self.remainingSpells
        )
    
    def RegisterMove(self,request,context):
        x=self.currentPosition.x
        y=self.currentPosition.y
        if request.direction=="UP":
            if x==0:
                return labyrinth_pb2.MoveResponse(status="2")
            else:
                x-=1
        elif request.direction=="DOWN":
            if x==self.height-1:
                return labyrinth_pb2.MoveResponse(status="2")
            else:
                x+=1
        elif request.direction=="LEFT":
            if  y==0:
                return labyrinth_pb2.MoveResponse(status="2")
            else:
                y-=1
        elif request.direction=="RIGHT":
            if y==self.width-1:
                return labyrinth_pb2.MoveResponse(status="2")
            else:
                y+=1
        type_tile=self.labyrinth[x][y]

        if x==self.width-1 and y==self.height-1:
            self.currentPosition.x=x
            self.currentPosition.y=y
            return labyrinth_pb2.MoveResponse(status="3")

        elif type_tile==1:
            self.playerScore+=1
            self.currentPosition.x=x
            self.currentPosition.y=y
            self.labyrinth[x][y]=0
            return labyrinth_pb2.MoveResponse(status="1")
        
        elif type_tile==2:
            self.healthPoints-=1
            return labyrinth_pb2.MoveResponse(status="2")
        else:
            self.currentPosition.x=x
            self.currentPosition.y=y
            return labyrinth_pb2.MoveResponse(status="1")

    def Revelio(self,request,context):
        self.remainingSpells-=1
        tgt_pos=request.target
        tile=request.tile_type
        res=[]
        x=tgt_pos.x
        y=tgt_pos.y
        # print("Inside Server")
        if self.labyrinth[x][y]==tile:
            res.append(labyrinth_pb2.Position(x=x,y=y))
        if x-1>=0 and y-1>=0 and x-1<self.height and y-1<self.height and self.labyrinth[x-1][y-1]==tile:
            res.append(labyrinth_pb2.Position(x=x-1,y=y-1))
        if y-1>=0 and  y-1<self.height and self.labyrinth[x][y-1]==tile:
            res.append(labyrinth_pb2.Position(x=x,y=y-1))
        if x+1>=0 and y-1>=0 and x+1<self.height and y-1<self.height and self.labyrinth[x+1][y-1]==tile:
            res.append(labyrinth_pb2.Position(x=x+1,y=y-1))
        if x+1>=0 and x+1<self.height  and self.labyrinth[x+1][y]==tile:
            res.append(labyrinth_pb2.Position(x=x+1,y=y))
        if x+1>=0 and y+1>=0 and x+1<self.height and y+1<self.height and self.labyrinth[x+1][y+1]==tile:
            res.append(labyrinth_pb2.Position(x=x+1,y=y+1))
        if  y+1>=0  and y+1<self.height and self.labyrinth[x][y+1]==tile:
            res.append(labyrinth_pb2.Position(x=x,y=y+1))
        if x-1>=0 and y+1>=0 and x-1<self.height and y+1<self.height and self.labyrinth[x-1][y+1]==tile:
            res.append(labyrinth_pb2.Position(x=x-1,y=y+1))
        if x-1>=0 and x-1<self.height and self.labyrinth[x-1][y]==tile:
            res.append(labyrinth_pb2.Position(x=x-1,y=y))

        for position in res:
            yield position  # Streaming the positions one by one

    
    def Bombarda(self,request,context):
        self.remainingSpells-=1
        for pos in request:
   
            self.labyrinth[pos.x][pos.y]=0


        return labyrinth_pb2.EmptyResponse()

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    labyrinth_pb2_grpc.add_LabyrinthServicer_to_server(Labyrinth('input.txt'), server)
    server.add_insecure_port('[::]:50051')
    print("Starting server on port 50051...")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()



        

