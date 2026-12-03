import React, { useEffect, useState } from "react";
import { Database, Download, Play } from "lucide-react";
import { StatusBadge } from "../components/StatusBadge";
import { api } from "../services/api";
import type { DatasetMetadata } from "../types/vyomastra";

const EXTERNAL_DATASETS = [
  { name: "ERA5 Atmospheric Reanalysis", category: "Historical Reanalysis", status: "NOT CONNECTED" },
  { name: "NOAA GFS & IGRA Radiosonde", category: "Forecast / Observations", status: "ON-DEMAND" },
  { name: "OPS-SAT Anomaly Benchmark", category: "Satellite Telemetry", status: "REGISTRY READY" },
  { name: "CloudSEN12", category: "Satellite Computer Vision", status: "REGISTRY READY" },
  { name: "WeatherBench 2", category: "Weather AI Benchmark", status: "REGISTRY READY" },
];

export const DataCenterPage: React.FC = () => {
  const [datasets, setDatasets] = useState<DatasetMetadata[]>([]);
  const [datasetName, setDatasetName] = useState("vym_edu_pilot_v1");
  const [scenarioCount, setScenarioCount] = useState(6);
  const [durationS, setDurationS] = useState(90);
  const [sampleDtS, setSampleDtS] = useState(1.0);
  const [seed, setSeed] = useState(42);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedQuality, setSelectedQuality] = useState<Record<string, unknown> | null>(null);

  const loadDatasets = async () => {
    try {
      const list = await api.listDatasets();
      setDatasets(list);
    } catch {
      // ignore if backend offline
    }
  };

  useEffect(() => {
    void loadDatasets();
  }, []);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setError(null);
    try {
      await api.generateDataset({
        dataset_name: datasetName,
        vehicle_name: "VYM-EDU-1 (Educational 6-DOF Reference)",
        scenario_count: scenarioCount,
        duration_s: durationS,
        sample_dt_s: sampleDtS,
        dataset_seed: seed,
      });
      setTimeout(() => void loadDatasets(), 1500);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Dataset generation failed");
    } finally {
      setGenerating(false);
    }
  };

  const inspectQuality = async (id: string) => {
    try {
      const q = await api.getDatasetQuality(id);
      setSelectedQuality(q);
    } catch {
      setSelectedQuality(null);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-base font-semibold tracking-wide text-[#C8D0DA]">
            SCIENTIFIC DATA CENTER &amp; AI DATASET GENERATOR
          </h1>
          <p className="text-xs text-[#788596]">
            Generate reproducible 6-DOF Parquet datasets for future AI research.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <StatusBadge
            status={datasets.some((d) => d.job_status === "COMPLETED") ? "ONLINE" : "NOT_INITIALISED"}
            label={
              datasets.some((d) => d.job_status === "COMPLETED")
                ? "AI DATASET: GENERATED"
                : "AI DATASET: NONE"
            }
          />
          <StatusBadge status="NOT_TRAINED" label="AI MODEL: NOT TRAINED" />
        </div>
      </div>

      {/* Dataset Generation Form */}
      <form
        onSubmit={handleGenerate}
        className="grid grid-cols-1 gap-3 rounded-lg border border-[#1E293B] bg-[#101827] p-4 sm:grid-cols-3 lg:grid-cols-6"
      >
        <label className="block text-xs sm:col-span-2">
          <span className="font-mono text-[#788596]">DATASET NAME</span>
          <input
            type="text"
            required
            value={datasetName}
            onChange={(e) => setDatasetName(e.target.value)}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>
        <label className="block text-xs">
          <span className="font-mono text-[#788596]">SCENARIOS</span>
          <input
            type="number"
            min={3}
            max={100}
            value={scenarioCount}
            onChange={(e) => setScenarioCount(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>
        <label className="block text-xs">
          <span className="font-mono text-[#788596]">DURATION (s)</span>
          <input
            type="number"
            min={20}
            max={600}
            value={durationS}
            onChange={(e) => setDurationS(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>
        <label className="block text-xs">
          <span className="font-mono text-[#788596]">DT (s)</span>
          <input
            type="number"
            min={0.5}
            max={5}
            step={0.5}
            value={sampleDtS}
            onChange={(e) => setSampleDtS(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>
        <label className="block text-xs">
          <span className="font-mono text-[#788596]">SEED</span>
          <input
            type="number"
            value={seed}
            onChange={(e) => setSeed(Number(e.target.value))}
            className="mt-1 w-full rounded border border-[#1E293B] bg-[#080B12] px-2.5 py-1.5 font-mono text-xs text-[#C8D0DA]"
          />
        </label>

        <div className="flex items-center gap-2 sm:col-span-3 lg:col-span-6">
          <button
            type="submit"
            disabled={generating}
            className="inline-flex items-center gap-1.5 rounded border border-[#78B99A] bg-[#78B99A]/15 px-4 py-1.5 font-mono text-xs font-medium text-[#78B99A] hover:bg-[#78B99A]/25 disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {generating ? "QUEUING..." : "GENERATE 6-DOF PARQUET DATASET (VYM-EDU-1)"}
          </button>
          <button
            type="button"
            onClick={() => void loadDatasets()}
            className="rounded border border-[#1E293B] bg-[#171F2C] px-3 py-1.5 font-mono text-xs text-[#788596] hover:text-[#C8D0DA]"
          >
            REFRESH
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded border border-[#D76C70]/40 bg-[#D76C70]/10 p-3 text-xs text-[#D76C70]">
          {error}
        </div>
      )}

      {/* Generated Datasets Registry */}
      <div className="space-y-2">
        <h2 className="font-mono text-xs font-semibold text-[#C6A66B] uppercase">
          Generated Trajectory Datasets ({datasets.length})
        </h2>
        {datasets.map((d) => (
          <div
            key={d.dataset_id}
            className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[#1E293B] bg-[#101827] px-4 py-3 text-xs"
          >
            <div>
              <div className="flex items-center gap-2">
                <Database className="h-3.5 w-3.5 text-[#4FA7B5]" />
                <span className="font-mono font-semibold text-[#C8D0DA]">{d.dataset_id}</span>
                <StatusBadge
                  status={d.job_status === "COMPLETED" ? "ONLINE" : "NOT_INITIALISED"}
                  label={d.job_status}
                />
              </div>
              <div className="mt-1 font-mono text-[11px] text-[#788596]">
                Scenarios: {d.scenario_count} · Samples: {d.total_samples} · Size:{" "}
                {(d.size_bytes / 1024).toFixed(1)} KB · Validation: {d.validation_status}
              </div>
            </div>
            {d.job_status === "COMPLETED" && (
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => void inspectQuality(d.dataset_id)}
                  className="rounded border border-[#4FA7B5]/40 bg-[#4FA7B5]/10 px-2.5 py-1 font-mono text-[11px] text-[#83C8E8]"
                >
                  QUALITY
                </button>
                <a
                  href={api.getDatasetDownloadUrl(d.dataset_id, "train")}
                  className="inline-flex items-center gap-1 rounded border border-[#C6A66B]/40 bg-[#C6A66B]/10 px-2.5 py-1 font-mono text-[11px] text-[#C6A66B]"
                >
                  <Download className="h-3 w-3" /> TRAIN.PARQUET
                </a>
              </div>
            )}
          </div>
        ))}
      </div>

      {selectedQuality && (
        <div className="rounded-lg border border-[#1E293B] bg-[#101827] p-4">
          <div className="font-mono text-xs text-[#C6A66B] uppercase">Dataset Quality Report</div>
          <pre className="mt-2 max-h-48 overflow-auto font-mono text-[11px] text-[#83C8E8]">
            {JSON.stringify(selectedQuality, null, 2)}
          </pre>
        </div>
      )}

      {/* External Benchmark Registry */}
      <div className="space-y-2 pt-2">
        <h2 className="font-mono text-xs font-semibold text-[#788596] uppercase">
          External Scientific Dataset Registry
        </h2>
        {EXTERNAL_DATASETS.map((d) => (
          <div
            key={d.name}
            className="flex items-center justify-between rounded-lg border border-[#1E293B] bg-[#101827] px-4 py-2.5"
          >
            <div>
              <div className="text-xs font-medium text-[#C8D0DA]">{d.name}</div>
              <div className="font-mono text-[10px] text-[#788596]">{d.category}</div>
            </div>
            <StatusBadge
              status={d.status === "NOT CONNECTED" ? "NOT_CONNECTED" : "NOT_INITIALISED"}
              label={d.status}
            />
          </div>
        ))}
      </div>
    </div>
  );
};
