import React from "react";
import { Link, useLocation } from "react-router-dom";

export function TopNav(){
  const loc = useLocation();
  const active = (path)=> loc.pathname===path ? "bg-gray-900 text-white" : "text-gray-200 hover:bg-gray-700 hover:text-white";
  return (
    <div className="bg-gray-800">
      <div className="mx-auto px-3 py-2 max-w-[98vw] flex items-center gap-2">
        <div className="text-white font-bold">Fantasy Football</div>
        <nav className="flex items-center gap-1 ml-4">
          <Link className={`px-3 py-1.5 rounded ${active("/")}`} to="/">Timeline</Link>
          <Link className={`px-3 py-1.5 rounded ${active("/draft-prep")}`} to="/draft-prep">Draft Prep</Link>
        </nav>
      </div>
    </div>
  )
}