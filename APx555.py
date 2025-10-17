import clr 
clr.AddReference(r"C:\\Program Files\\Audio Precision\\APx500 8.0\\API\\AudioPrecision.API.dll")    
clr.AddReference(r"C:\\Program Files\\Audio Precision\\APx500 8.0\\API\\AudioPrecision.API2.dll") 
from AudioPrecision.API import *

class APx555:
    def __init__(self, mode): 
        self.apx = APx500_Application(mode)
        self.apx.Visible = True

    def open_project(self, project_path):
        self.apx.OpenProject(project_path)

    def sample_rate(self, rate):
        if self.apx.OperatingMode == APxOperatingMode.BenchMode:
            self.apx.BenchMode.Setup.SerialDigitalTransmitter.SampleRate.Value = rate
        else:
            self.apx.SignalPathSetup.SerialDigitalTransmitter.SampleRate.Value = rate        

    def start_measurement(self, measurement):
        measurement.Start()
        while measurement.IsStarted:
            pass

    # only for bench mode
    def start_measurement_non_blocking(self, measurement):
        measurement.Start()

    def save_graph(self, file_path, measurement, tag_list=None):
        if tag_list:
            tag = "_" + "_".join(str(c) for c in tag_list)
        else:
            tag = ""
        for i in range(measurement.Graphs.Count):
            graph = measurement.Graphs[i]
            filename = f"{file_path}\\{graph.Name}{tag}.png"
            graph.Show()
            graph.Save(filename, GraphImageType.PNG)

    def clear_data(self, measurement):
        measurement.ClearData()

    # only for sequence mode
    def show_measurement(self, signal_path, measurement):
        self.apx.ShowMeasurement(signal_path, measurement)

    def append_graph_data(self, measurement):
        measurement.Append = True

    def not_append_graph_data(self, measurement):
        measurement.Append = False

    def set_x_axis_range(self, result, x_axis_min, x_axis_max):
        result.XAxis.Minimum = x_axis_min
        result.XAxis.Maximum = x_axis_max

