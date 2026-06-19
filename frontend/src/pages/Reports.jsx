import { FileText, Download, FileSpreadsheet } from 'lucide-react';

const Reports = () => {
  const downloadCSV = () => {
    window.location.href = 'http://localhost:8000/api/report/csv';
  };

  const downloadPDF = () => {
    window.location.href = 'http://localhost:8000/api/report/pdf';
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h2 className="text-xl font-semibold text-slate-800 mb-2">Automated System Reports</h2>
        <p className="text-slate-500 mb-8">Generate and download comprehensive performance, consistency, and metrics reports.</p>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="border border-slate-200 rounded-xl p-6 flex flex-col items-center text-center hover:border-blue-300 transition-colors">
            <div className="bg-blue-50 p-4 rounded-full mb-4">
              <FileText className="w-10 h-10 text-blue-600" />
            </div>
            <h3 className="text-lg font-bold text-slate-800 mb-2">PDF Executive Report</h3>
            <p className="text-sm text-slate-500 mb-6">A formatted, easy-to-read document containing charts, metrics, and high-level summaries.</p>
            <button 
              onClick={downloadPDF}
              className="mt-auto flex items-center justify-center w-full bg-slate-900 hover:bg-slate-800 text-white py-2.5 rounded-lg font-medium transition-colors"
            >
              <Download className="w-4 h-4 mr-2" />
              Download PDF
            </button>
          </div>

          <div className="border border-slate-200 rounded-xl p-6 flex flex-col items-center text-center hover:border-emerald-300 transition-colors">
            <div className="bg-emerald-50 p-4 rounded-full mb-4">
              <FileSpreadsheet className="w-10 h-10 text-emerald-600" />
            </div>
            <h3 className="text-lg font-bold text-slate-800 mb-2">CSV Data Export</h3>
            <p className="text-sm text-slate-500 mb-6">Raw data export of all performance and consistency benchmarks for external analysis.</p>
            <button 
              onClick={downloadCSV}
              className="mt-auto flex items-center justify-center w-full bg-slate-900 hover:bg-slate-800 text-white py-2.5 rounded-lg font-medium transition-colors"
            >
              <Download className="w-4 h-4 mr-2" />
              Download CSV
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Reports;
