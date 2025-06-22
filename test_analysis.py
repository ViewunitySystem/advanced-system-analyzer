#!/usr/bin/env python3
"""
Test script to run system analysis and see the data structure
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from system_analyzer import AdvancedSystemAnalyzer

def main():
    print("🔍 Testing System Analyzer...")
    
    analyzer = AdvancedSystemAnalyzer()
    
    print("Running comprehensive analysis...")
    results = analyzer.run_comprehensive_analysis()
    
    print("\n📊 Analysis Results Structure:")
    print("=" * 50)
    
    for key, value in results.items():
        print(f"\n🔑 Key: {key}")
        print(f"📝 Type: {type(value)}")
        if hasattr(value, 'to_dict'):
            print(f"📋 Data: {value.to_dict()}")
        elif isinstance(value, list):
            print(f"📋 List length: {len(value)}")
            if value and hasattr(value[0], 'to_dict'):
                print(f"📋 First item: {value[0].to_dict()}")
        elif isinstance(value, dict):
            print(f"📋 Dict keys: {list(value.keys())}")
        else:
            print(f"📋 Value: {value}")
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    main() 