"""Local, call-only barge-in. Keep the onset and finish the interrupted utterance."""
import threading

class PlaybackStop:
    def __init__(self,outer):
        self.outer=outer
        self.cut=threading.Event()
    def is_set(self):
        return self.outer.is_set() or self.cut.is_set()

def run(play,outer,muted,open_mic,gate,notify):
    stop=PlaybackStop(outer)
    done=threading.Event()
    errors=[]
    def output():
        try:play(stop)
        except Exception as exc:errors.append(exc)
        finally:done.set()
    thread=threading.Thread(target=output,daemon=True)
    gate.reset()
    thread.start()
    interrupted=False
    try:
        with open_mic() as mic:
            notify('Speak to interrupt')
            while not outer.is_set() and not muted():
                if done.is_set() and not interrupted:break
                frame,overflow=mic.read(512)
                if outer.is_set() or muted():break
                if overflow:
                    gate.reset()
                    if interrupted:return None
                    continue
                complete=gate.push(frame[:,0].copy())
                if not interrupted and gate.parts and gate.voiced>=6 and sum(gate.votes)>=4:
                    interrupted=True
                    stop.cut.set()
                    notify('Listening')
                if complete and interrupted:
                    return gate.audio()
    finally:
        if outer.is_set() or interrupted:stop.cut.set()
        thread.join()
        gate.reset()
        if errors and not stop.is_set():raise errors[0]
    return None
