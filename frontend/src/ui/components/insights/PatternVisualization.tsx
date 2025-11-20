import React from 'react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import { Tooltip as UITooltip } from '@/ui/components/common/Tooltip';
import type { PatternAnalysis } from '@/types/insights';

interface PatternVisualizationProps {
  pattern: PatternAnalysis;
}

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

export function PatternVisualization({ pattern }: PatternVisualizationProps) {
  const { visualization_data } = pattern;

  // Line Chart for Philosophical Alignment Over Time
  if (visualization_data.type === 'line' && visualization_data.data) {
    const chartData = visualization_data.data.labels?.map((label: string, index: number) => ({
      name: label,
      value: visualization_data.data.datasets[0]?.data[index] || 0
    })) || [];

          return (
            <div className="bg-white p-4 rounded-lg border border-gray-200">
              <div className="flex items-center justify-between mb-4 flex-wrap gap-2">
                <h3 className="text-lg font-semibold" id="chart-title-line">
                  Philosophical Alignment Over Time
                </h3>
                <UITooltip content="This chart shows how your philosophical alignment evolves based on your choices, dialogues, and reflections over time." position="left">
                  <button
                    type="button"
                    className="text-gray-400 hover:text-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 rounded-full"
                    aria-label="Learn more about this chart"
                  >
                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-.718-1.713A3 3 0 0113 8a3.001 3.001 0 01-2 2.829V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clipRule="evenodd" />
                    </svg>
                  </button>
                </UITooltip>
              </div>
              <div role="img" aria-label="Line chart showing philosophical alignment over time" aria-describedby="chart-desc-line">
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <p id="chart-desc-line" className="sr-only">
                This chart displays how philosophical alignment changes over time based on your choices and interactions.
              </p>
            </div>
          );
  }

  // Bar Chart for Choice Distribution
  if (visualization_data.type === 'bar' && visualization_data.data) {
    const chartData = visualization_data.data.labels?.map((label: string, index: number) => ({
      name: label,
      value: visualization_data.data.datasets[0]?.data[index] || 0
    })) || [];

    return (
      <div className="bg-white p-4 rounded-lg border border-gray-200">
        <div className="flex items-center justify-between mb-4 flex-wrap gap-2">
          <h3 className="text-lg font-semibold" id="chart-title-bar">
            Choice Distribution
          </h3>
          <UITooltip content="This chart shows the distribution of your choices across different categories or types." position="left">
            <button
              type="button"
              className="text-gray-400 hover:text-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 rounded-full"
              aria-label="Learn more about this chart"
            >
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-.718-1.713A3 3 0 0113 8a3.001 3.001 0 01-2 2.829V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clipRule="evenodd" />
              </svg>
            </button>
          </UITooltip>
        </div>
        <div role="img" aria-label="Bar chart showing choice distribution" aria-describedby="chart-desc-bar">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#10b981" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <p id="chart-desc-bar" className="sr-only">
          This chart shows the distribution of your choices across different categories or types.
        </p>
      </div>
    );
  }

  // Pie Chart for Distribution
  if (visualization_data.type === 'pie' && visualization_data.data) {
    const chartData = visualization_data.data.labels?.map((label: string, index: number) => ({
      name: label,
      value: visualization_data.data.datasets[0]?.data[index] || 0
    })) || [];

    return (
      <div className="bg-white p-4 rounded-lg border border-gray-200">
        <h3 className="text-lg font-semibold mb-4" id="chart-title-pie">
          Distribution
        </h3>
        <div role="img" aria-label="Pie chart showing distribution" aria-describedby="chart-desc-pie">
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <p id="chart-desc-pie" className="sr-only">
          This pie chart shows the proportional distribution of values across different categories.
        </p>
      </div>
    );
  }

  // Fallback for unknown types
  return (
    <div className="bg-white p-4 rounded-lg border border-gray-200">
      <h3 className="text-lg font-semibold mb-4">Pattern Data</h3>
      <pre className="text-xs bg-gray-50 p-3 rounded overflow-auto" role="textbox" aria-label="Pattern data in JSON format">
        {JSON.stringify(pattern.pattern_data, null, 2)}
      </pre>
    </div>
  );
}

