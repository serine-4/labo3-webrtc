from aiortc import VideoStreamTrack, RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.signaling import TcpSocketSignaling
import cv2
import asyncio
from av import VideoFrame
import fractions

class WebcamVideoStreamTrack(VideoStreamTrack):
    def __init__(self, camera_id):
        super().__init__()
        self.web_cam = cv2.VideoCapture(camera_id)
        #self.web_cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        #self.web_cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.frame_count = 0

    async def recv(self):

        self.frame_count += 1
        #await asyncio.sleep(1/30)
        ret, frame = self.web_cam.read()
        if not ret:
            return None
        print("captured frame")
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        video_frame = VideoFrame.from_ndarray(frame_rgb, format="rgb24")
        video_frame.pts = self.frame_count
        video_frame.time_base = fractions.Fraction(1, 30)
        return video_frame


async def setup_and_run_server(server_ip, server_port, webcam_id):
    signaling = TcpSocketSignaling(server_ip, server_port)
    connection = RTCPeerConnection()
    video_streamer = WebcamVideoStreamTrack(webcam_id)
    connection.addTrack(video_streamer)
    await signaling.connect()

    offer = await connection.createOffer()
    await connection.setLocalDescription(offer)
    await signaling.send(connection.localDescription)
    while True:
        msg = await signaling.receive()
        if isinstance(msg, RTCSessionDescription):
            await connection.setRemoteDescription(msg)
        elif msg is None:
            break
    
    print("Closing connection")
    await connection.close()
    #response = await signaling.receive()
    #await connection.setRemoteDescription(response)

    #print("Serveur pret - Streaming en cours...")
    #while True:
    #    await asyncio.sleep(1)
