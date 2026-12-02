import React, { useEffect } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { MissionControlLayout } from "./layouts/MissionControlLayout";
import { OverviewPage } from "./pages/OverviewPage";
import { MissionConfigPage } from "./pages/MissionConfigPage";
import { VehicleConfigPage } from "./pages/VehicleConfigPage";
import { LaunchSitePage } from "./pages/LaunchSitePage";
import { SimulationPage } from "./pages/SimulationPage";
import { TelemetryPage } from "./pages/TelemetryPage";
import { AIIntelligencePage } from "./pages/AIIntelligencePage";
import { OrbitalAnalysisPage } from "./pages/OrbitalAnalysisPage";
import { WeatherIntelligencePage } from "./pages/WeatherIntelligencePage";
import { DataCenterPage } from "./pages/DataCenterPage";
import { ReportsPage } from "./pages/ReportsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { useMissionStore } from "./stores/useMissionStore";

export const App: React.FC = () => {
  const fetchInitialData = useMissionStore((s) => s.fetchInitialData);

  useEffect(() => {
    void fetchInitialData();
  }, [fetchInitialData]);

  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MissionControlLayout />}>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/mission-config" element={<MissionConfigPage />} />
          <Route path="/vehicle-config" element={<VehicleConfigPage />} />
          <Route path="/launch-site" element={<LaunchSitePage />} />
          <Route path="/simulation" element={<SimulationPage />} />
          <Route path="/telemetry" element={<TelemetryPage />} />
          <Route path="/ai-intelligence" element={<AIIntelligencePage />} />
          <Route path="/orbital" element={<OrbitalAnalysisPage />} />
          <Route path="/weather" element={<WeatherIntelligencePage />} />
          <Route path="/data-center" element={<DataCenterPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

export default App;
