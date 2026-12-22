package PyfmuCsvSourceSink {
  private import ScalarValues::*;
  private import PysspCore::*;

  attribute def PyfmuCsvSourceSinkDefaultExperiment :> DefaultExperiment {
    attribute startTime = 0.0;
    attribute stopTime = 1.0;
  }

  attribute def ScenarioSet :> ParameterSet {
    attribute k = 1.0;
  }

  port def CsvSourceParameters :> ParameterInterface {
    attribute csv_path : String;
  }

  port def GainParameters :> ParameterInterface {
    attribute k : Real;
  }

  port def RealSignal {
    attribute value : Real;
  }

  attribute def BaselineExperiment :> Experiment {
    attribute startTime = 0.0;
    attribute stopTime = 1.0;
    attribute stepSize = 0.001;
  }

  part def CsvComponent;

  attribute def CsvSourceFmu :> FmuMetadata {
    attribute source = "artifacts/build/pyfmi_csv_source_sink/CsvSource.fmu";
    attribute implementation = "CoSimulation";
  }

  attribute def GainFmu :> FmuMetadata {
    attribute source = "models/fmu/Modelica.Blocks.Math.Gain/fmu";
    attribute implementation = "CoSimulation";
  }

  part def CsvSource :> CsvComponent, FmuModel {
    attribute fmu_meta : CsvSourceFmu;
    in port parameters : CsvSourceParameters;
    out port y : RealSignal;
  }

  part def Gain :> FmuModel {
    attribute fmu_meta : GainFmu;
    in port parameters : GainParameters;
    in port u : RealSignal;
    out port y : RealSignal;
  }

  part def System :> SspModel {
    attribute defaults : PyfmuCsvSourceSinkDefaultExperiment;

    attribute scenario : ScenarioSet;
    part source : CsvSource;
    part sink : Gain;
    connect source.y to sink.u;
    bind sink.parameters.k = scenario.k;
  }

  part def baseline :> Analysis {
    doc /* CSV source driving a gain sink; the System owns the scenario. */
    attribute experiment_baseline : BaselineExperiment;
    part sut : System;
  }
}
