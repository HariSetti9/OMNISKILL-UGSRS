"""Native MuJoCo walking and balance experiment."""
import json, time, shutil, sys, uuid
from PySide6.QtWidgets import (QApplication,QWidget,QVBoxLayout,QLabel,QPushButton,
                               QComboBox,QListWidget,QSpinBox,QSizePolicy)
from PySide6.QtGui import QPixmap,QImage,QDesktopServices
from PySide6.QtCore import Qt,QUrl
from transfer_physics import rig,mj,np,Path
from track_study import track,SOURCE
from lab_view import renderer,image,present
def report(rows):
    return [sum(r["status"]=="Walking" for r in rows if r["force"]==f) for f in (1,2,3,4)]
def write(path,data):
    path.write_text(json.dumps(data,indent=2),encoding='utf8')

class Lab:
    def __init__(self):
        self.scene=QWidget()
        self.panel=QWidget()
        self.scene.setWindowTitle('OMNISKILL   /   Walking transfer')
        self.panel.setWindowTitle('OMNISKILL   /   Controls')
        rect=QApplication.primaryScreen().availableGeometry()
        width=int(rect.width()*.69)
        for win,x,w in [(self.scene,0,width),(self.panel,width,rect.width()-width)]:
            win.setGeometry(rect.x()+x+6,rect.y()+38,w-12,rect.height()-54)
            QVBoxLayout(win)
        def put(win,item):
            win.layout().addWidget(item)
            return item
        self.title=put(self.scene,QLabel('Unitree H1'))
        self.title.setStyleSheet('font-size:22px;color:#69ebc9;font-weight:bold')
        self.pic=put(self.scene,QLabel())
        self.pic.setAlignment(Qt.AlignCenter)
        self.pic.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Expanding)
        self.status=put(self.scene,QLabel(''))
        self.status.setWordWrap(True)
        put(self.panel,QLabel("OMNISKILL    /    Controls")).setStyleSheet("color:#69ebc9;font-size:20px")
        self.info=put(self.panel,QLabel())
        self.info.setWordWrap(True)
        self.go=put(self.panel,QPushButton('Start'))
        self.go.setStyleSheet('background:#63e5bf;color:#092335;font-weight:bold')
        self.go.clicked.connect(self.action)
        self.pause=put(self.panel,QPushButton('Pause'))
        self.pause.setEnabled(False)
        self.pause.clicked.connect(self.toggle)
        self.files=put(self.panel,QPushButton('Open trial files'))
        self.files.clicked.connect(lambda:QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.folder))))
        self.files.setEnabled(False)
        self.paused=False
        self.stage=0
        self.cam=mj.MjvCamera()
        self.cam.lookat[:]=[.25,0,1]
        self.cam.distance=2.7
        self.cam.azimuth=112
        self.cam.elevation=-14
        self.scene.show()
        self.panel.show()
        QApplication.processEvents()
        self.reset_button=QPushButton("Restart demonstration")
        self.panel.layout().addWidget(self.reset_button)
        self.title.setWordWrap(True)
        self.title.setMinimumHeight(54)
        self.status.setMinimumHeight(52)
        self.pic.setScaledContents(False)
    def size(self,count):
        QApplication.processEvents()
        scale=self.pic.devicePixelRatioF()
        width=max(160,int(self.pic.width()*scale)//count)
        return width,max(140,min(int(self.pic.height()*scale),int(width*1.24)))
    def toggle(self):
        self.paused=not self.paused
        self.pause.setText('Resume' if self.paused else 'Pause')

    def delay(self,seconds):
        end=time.monotonic()+seconds
        while True:
            QApplication.processEvents()
            if not self.scene.isVisible() or not self.panel.isVisible():raise SystemExit
            if not self.paused and time.monotonic()>=end:return
            time.sleep(.003)

base=Path(__file__).resolve().parent
def read(name):return json.loads((base/name).read_text())
class Guide(Lab):
    track=True
    def __init__(self):
        super().__init__()
        self.stairs=False
        self.scene.setWindowTitle('OMNISKILL   /   Walking transfer')
        self.panel.layout().itemAt(0).widget().setText('OMNISKILL    /    Controls')
        self.details=QLabel()
        self.details.setMinimumHeight(80)
        self.details.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Ignored)
        self.details.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.details.setWordWrap(True)
        self.details.setStyleSheet('background:#102c40;padding:12px;color:#ffffff')
        self.panel.layout().insertWidget(2,self.details,1)
        self.reset_button.clicked.connect(self.reset)
        self.reset_button.setText('Restart demonstration')
        self.fit=read('track_fit.json')['settings']
        self.reset()
    def dims(self):
        w,h=self.size(1)
        w=min(w,int(h*2.4))
        return w,int(w/2.4)
    def reset(self):
        self.n=0
        self.folder=base/'sessions'/('guide-'+uuid.uuid4().hex[:10])
        self.path=self.folder/'H1-copy.npz'
        self.files.setEnabled(False)
        self.title.setText('Can Booster T1 use Unitree H1’s walking skill?')
        self.info.setText('Teacher   /   Unitree H1')
        self.details.setText('The teacher already has a walking network.\n\nA forward push starts at 1.794 s and lasts 0.12 s.\n\nEvery trial uses 4 N per kg of robot mass.')
        self.status.setText('Follow the floor marks. Each gap is one metre.')
        m=rig(False,0);d=mj.MjData(m);mj.mj_forward(m,d)
        with renderer(m,*self.dims()) as r:present(self,[image(self,r,m,d,'Stand','Unitree H1')])
        self.next_label()
    def next_label(self):
        self.go.setText(f'{self.n+1:02}   {self.names[self.n]}' if self.n<len(self.names) else 'Start again')
    def action(self):
        if self.n==len(self.names):return self.reset()
        self.go.setEnabled(False);self.reset_button.setEnabled(False)
        i=self.n
        self.info.setText(self.go.text())
        self.title.setText(self.names[i])
        if i==0:
            self.folder.mkdir(parents=True);self.files.setEnabled(True)
            write(self.folder/'before.json',dict(walking_policy=None,controller='standing only'))
            self.play('H1','Pretrained H1 reads joint motion and body tilt. It updates its leg commands as it walks.')
        if i==1:
            with np.load(SOURCE) as z:
                self.details.setText('data/h1/weights.npz\n\n8 arrays   /   29,802 numbers\n\nFirst values, rounded\n\n'+ '\n'.join(f'{k}     {z[k].flat[0]:+.6f}' for k in z.files))
            self.status.setText('Weights multiply signals. Biases add offsets. These values help calculate movements from sensor readings.')
        if i==2:
            self.details.setText('10 joint targets per update\n\n6 hip movements\nTurn, tilt and bend each hip.\n\n2 knees\nBend or straighten.\n\n2 ankles\nPoint each foot up or down.\n\nA separate rule handles sideways ankle tilt.')
            self.status.setText('Example: arr_3[0] adds 0.066281 to the first hip output. Other inputs change the final target on every update.')
        if i==4:
            prior=[r for r in read('track_results.json')['trials'] if r['force']==4 and r['tick']!=897]
            self.details.setText('Prior push times\n1.50, 1.70, 1.90 and 2.10 s\n\n'+'\n'.join(k+': '+str(sum(r['role']==k and r['status']=='Fell' for r in prior))+'/4 falls' for k in ['Original','Adjusted'])+'\n\nHigh risk. Continue only in simulation.')
            self.status.setText('These trials warn us that copying may fail. We will test a different push time and keep the failures.')
        if i==5:
            shutil.copyfile(SOURCE,self.path)
            if self.path.read_bytes()!=SOURCE.read_bytes():
                raise ValueError("H1 controller copy mismatch")
            with np.load(SOURCE) as a,np.load(self.path) as b:
                self.details.setText('H1 weights.npz  /  T1 H1-copy.npz\n\nSource             Copy\n'+'\n'.join(f'{a[k].flat[0]:+.6f}       {b[k].flat[0]:+.6f}' for k in a.files)+'\n\nExact file match\n0 network updates on T1')
            self.status.setText('The first value of each array is shown. We verified every byte in the copy.')
        self.n+=1;self.next_label()
        self.go.setEnabled(True);self.reset_button.setEnabled(True)
class First(Guide):
    def __init__(self):
        self.names=['Watch H1 walk','Read H1 weights','See the leg joints','Inspect T1 before transfer','Review earlier risk','Copy and verify','Try previous settings','Review T1 tuning','Inspect balance feedback','Repeat the same push','See all 100 tests']
        super().__init__()
        self.next_label()
        self.details.setText('Pretrained Unitree H1\n\nWatch the feet first. The push is allowed only after both feet advance and the body travels at least 0.50 m.\n\nForward push at 4.452 s\n4 N/kg for 0.12 s')
        self.prev=read('walk_first_previous.json')
        self.curr=read('walk_first_candidate.json')
        self.new=self.curr['settings']
        self.fit=self.prev['settings']
        assert self.fit==read('track_fit.json')['settings']
    def reset(self):
        super().reset()
        self.details.setText('Watch the feet first. The push is allowed only after both feet advance and the body travels at least 0.50 m.\n\nForward push at 4.452 s\n4 N/kg for 0.12 s')
    def action(self):
        i=self.n
        if i>=len(self.names):return self.reset()
        if i in (0,1,2,4,5):return super().action()
        self.go.setEnabled(False);self.reset_button.setEnabled(False)
        self.info.setText(self.go.text());self.title.setText(self.names[i])
        if i==3:
            m=rig(True,0,True);d=mj.MjData(m);mj.mj_resetDataKeyframe(m,d,0);mj.mj_forward(m,d)
            with renderer(m,*self.dims()) as r:present(self,[image(self,r,m,d,'Stand','T1   /   Initial pose')])
            self.details.setText('before.json\n\nwalking_policy = null\ncontroller = standing only\n\nNo walking controller yet. No push is applied in this view.')
            self.status.setText('This is a file and pose check. It is not a failed walking trial.')
        if i==6:self.play('Previous','Earlier T1 settings\nMotor scale 0.653\nClock 1.358x\n\nWatch how far T1 walks before the push.')
        if i==7:
            self.details.setText('Six rounds of simulation\n384 training runs\n\nWe varied push time and direction. Candidates that stayed upright and made progress guided the next round.\n\nH1 network updates: 0')
            self.status.setText('We tuned motor settings and feedback on T1. The original H1 network stayed fixed.')
        if i==8:
            self.details.setText('Hip and ankle feedback\n\nBody tilt and rotation speed now change motor commands during each step.\n\nMotor scale 0.653 → 0.628\nClock 1.358 → 1.302x\nAnkle gain 30.1 → 73.1\n\nFull values in settings.json')
            write(self.folder/'settings.json',dict(zip(['motor_scale','clock','pose_scale','ankle_gain','bias','ankle_damping_delta','hip_pitch','ankle_pitch','hip_roll'],self.new)))
            self.status.setText('Several settings changed together. This comparison tests the combined effect.')
        if i==9:self.play('New','Updated T1 settings\n\nSame body, same starting pose, same H1 network and same push.\n\nA longer walk is required after the push.')
        if i==10:
            a,b=report(self.prev['rows']),report(self.curr['rows'])
            self.details.setText('Passed trials\n\nForce     Previous    New\n'+'\n'.join(f'{k+1} N/kg      {a[k]}/{n}        {b[k]}/{n}' for k,n in enumerate([20,20,20,40]))+f'\n\nOverall     {sum(a)} → {sum(b)} / 100\n\nFour push directions. Each test used a different time.')
            self.status.setText('This example was selected to show improvement. In three other cases the earlier settings passed and the new ones failed.')
        self.n+=1;self.next_label()
        self.go.setEnabled(True);self.reset_button.setEnabled(True)
    def play(self,role,detail):
        self.title.setText(('Unitree H1' if role=='H1' else 'Booster T1   /   '+role)+'     •     Walk first, then push')
        self.details.setText(detail)
        self.pause.setEnabled(True)
        with renderer(rig(role!='H1',0),*self.dims()) as r:
            def draw(m,d,phase):
                present(self,[image(self,r,m,d,phase,role)])
                label='Walking before push' if d.time<4.452 else 'Push applied' if phase=='Push' else 'Balance lost' if phase=='Lost balance' else 'After push'
                self.status.setText(f'{label}     /     Position {d.qpos[0]:.2f} m')
                self.delay(.13 if phase=='Push' else .032)
            row=track(role,4,2226,path=SOURCE if role=='H1' else self.path,draw=draw,settings={'Previous':self.fit,'New':self.new}.get(role),require_walk=True)
        self.pause.setEnabled(False)
        write(self.folder/(role+'.json'),row)
        if row['applied']:
            self.details.setText(detail+f"\n\nBefore push: {row['before_m']:.2f} m\nLeft and right feet advanced {row['feet_before_m'][0]:.2f} and {row['feet_before_m'][1]:.2f} m.")
        self.status.setText(f"{row['status']}   /   Position {row['position']:.2f} m   /   Trial time {row['seconds']:.2f} s")
if __name__=='__main__':
    app=QApplication(sys.argv)
    app.setStyleSheet('QWidget{background:#091825;color:#edfbff;font:16px Arial} QPushButton{background:#19384e;padding:9px;border-radius:5px} QPushButton:disabled{color:#879bad}')
    lab=First()
    app.exec()

