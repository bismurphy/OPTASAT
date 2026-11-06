from PyQt5.QtWidgets import QPushButton
from PyQt5 import QtCore
import pyqtgraph as pg
import datetime
import numpy as np

from skyfield.api import load, EarthSatellite, utc

class two_sat_dist_plot():
    def __init__(self,window,initparams):
        #Iterate over everything in initparams.
        for key,value in initparams.items():
            #This does self.key = value, where key is a string.
            setattr(self, key, value)
        self.window = window
        self.box = pg.GraphicsLayoutWidget(window)
        self.window.grid.addWidget(self.box, self.grid_y, self.grid_x, self.grid_h, self.grid_w)
        self.box.setStyleSheet("border:2px solid black; border-radius: 5px;")
        self.box.setBackground(self.color)

        # Initialize the plot items to exist for us to populate later
        self.dataplot = self.box.addPlot(axisItems = {'bottom': pg.DateAxisItem(utcOffset=0)}, labels={'bottom': "Time (sec)","left":"Separation (km)"})
        self.plotline = self.dataplot.plot()
        self.dot = self.dataplot.plot([],[],symbolBrush='red')

        # Convert our known sat ID numbers into actual sat objects
        assert len(self.sats) == 2
        ts = load.timescale()
        self.sf_sats = [EarthSatellite.from_omm(
                            ts,self.window.cross_module_vars['sat_dicts'][sat_id]) 
                            for sat_id in self.sats]
        # Calculate a vector function which describes the separation between both sats
        self.sat_dist = self.sf_sats[0] - self.sf_sats[1]

        #Expansion button to make the main widget thing
        self.mainwidgetbutton = QPushButton("⛶",self.box)
        self.mainwidgetbutton.resize(30, 30)
        self.mainwidgetbutton.move(10,0)
        self.mainwidgetbutton.setStyleSheet("background-color:#bbbbbb")
        self.mainwidgetbutton.clicked.connect(lambda:self.window.set_largeCentralPanel(self))

        #Set up QTimer, every time it runs its cycle (set by self_update_ms) it will run self.update, which updates map
        self.updater = QtCore.QTimer()
        self.updater.timeout.connect(self.update)
        self.updater.start(self.self_update_ms)
        self.initialize_graph()
    # Calculate distances and draw graph
    def initialize_graph(self):
        ts = load.timescale()
        graph_center_x = ts.from_datetime(self.window.cross_module_vars['globaltime'])
        delta = datetime.timedelta(seconds=self.x_timerange)
        start = graph_center_x - delta
        end = graph_center_x + delta
        timestamps = ts.linspace(start,end,int(delta.total_seconds()*2))
        x = [t.utc_datetime().timestamp() for t in timestamps]
        y = np.linalg.norm(self.sat_dist.at(timestamps).position.km,axis=0)
        self.plotline.setData(x,y)
    # Position the dot for "now" on the graph
    def update(self):
        t = self.window.cross_module_vars['globaltime'].replace(tzinfo=utc)
        ts = load.timescale()
        y = np.linalg.norm(self.sat_dist.at(ts.from_datetime(t)).position.km)
        self.dot.setData([t.timestamp()], [y])

    # Rest of this is just from rectangle
    def export_data(self):
        return {"Name":self.name}
    #Go back to normal size and location when something else becomes the big widget
    def return_to_normal(self):
        self.window.grid.removeWidget(self.box)
        self.window.grid.addWidget(self.box, self.grid_y, self.grid_x, self.grid_h, self.grid_w)
    def enlarge(self,new_geometry):
        self.window.grid.removeWidget(self.box)
        self.window.grid.addWidget(self.box, new_geometry[1], new_geometry[0], new_geometry[3], new_geometry[2])
