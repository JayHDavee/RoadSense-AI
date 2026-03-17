import 'package:flutter/material.dart';

class AssignmentListScreen extends StatelessWidget {
  const AssignmentListScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('My Assignments'),
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
      ),
      body: ListView.builder(
        itemCount: 3,
        itemBuilder: (context, index) {
          return Card(
            margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: ListTile(
              leading: const Icon(Icons.add_road, color: Colors.blue),
              title: Text('SG Highway - Sector ${index + 1}'),
              subtitle: const Text('Due: 2026-03-20\nStatus: Pending Inspection'),
              isThreeLine: true,
              trailing: const Icon(Icons.chevron_right),
              onTap: () {
                // Navigate to test form (mock)
                showDialog(
                  context: context, 
                  builder: (context) => AlertDialog(
                    title: const Text('Start Inspection'),
                    content: const Text('Ensure you are on-site. GPS coordinates will be verified.'),
                    actions: [
                      TextButton(
                        onPressed: () => Navigator.pop(context), 
                        child: const Text('Cancel')
                      ),
                      ElevatedButton(
                        onPressed: () => Navigator.pop(context), 
                        child: const Text('Start')
                      )
                    ],
                  )
                );
              },
            ),
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          // Sync with backend
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Syncing with RoadSense Backend...'))
          );
        },
        child: const Icon(Icons.sync),
      ),
    );
  }
}
