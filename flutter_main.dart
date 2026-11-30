/// Mobile App - Sistema de Impressão 3D
/// Flutter app com múltiplas telas e integração com API REST

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:provider/provider.dart';

// ============================================================================
// MODELS
// ============================================================================

class Modelo {
  final int id;
  final String tipo;
  final String nome;
  final double tamanhoMb;
  final String dataCriacao;

  Modelo({
    required this.id,
    required this.tipo,
    required this.nome,
    required this.tamanhoMb,
    required this.dataCriacao,
  });

  factory Modelo.fromJson(Map<String, dynamic> json) {
    return Modelo(
      id: json['id'],
      tipo: json['tipo'],
      nome: json['nome'],
      tamanhoMb: json['tamanho_mb'].toDouble(),
      dataCriacao: json['data_criacao'],
    );
  }
}

class Impressao {
  final int id;
  final int modeloId;
  final String status;
  final String? material;
  final double? tempoHoras;
  final double? pesoGramas;

  Impressao({
    required this.id,
    required this.modeloId,
    required this.status,
    this.material,
    this.tempoHoras,
    this.pesoGramas,
  });

  factory Impressao.fromJson(Map<String, dynamic> json) {
    return Impressao(
      id: json['id'],
      modeloId: json['modelo_id'],
      status: json['status'],
      material: json['material'],
      tempoHoras: json['tempo_horas']?.toDouble(),
      pesoGramas: json['peso_gramas']?.toDouble(),
    );
  }
}

class Alerta {
  final String tipo;
  final String severidade;
  final String mensagem;
  final String timestamp;

  Alerta({
    required this.tipo,
    required this.severidade,
    required this.mensagem,
    required this.timestamp,
  });

  factory Alerta.fromJson(Map<String, dynamic> json) {
    return Alerta(
      tipo: json['tipo'],
      severidade: json['severidade'],
      mensagem: json['mensagem'],
      timestamp: json['timestamp'],
    );
  }
}

// ============================================================================
// SERVICES
// ============================================================================

class ApiService {
  static const String baseUrl = 'http://localhost:8000/api';

  String? _token;

  Future<bool> login(String username, String password) async {
    try {
      // TODO: Implementar chamada à API
      // var response = await http.post(
      //   Uri.parse('$baseUrl/../auth/login'),
      //   body: {'username': username, 'password': password},
      // );
      // _token = response.body;
      return true;
    } catch (e) {
      print('Erro no login: $e');
      return false;
    }
  }

  Future<List<Modelo>> obterModelos() async {
    try {
      // TODO: Implementar chamada à API
      // var response = await http.get(
      //   Uri.parse('$baseUrl/modelos'),
      //   headers: {'Authorization': 'Bearer $_token'},
      // );
      return [];
    } catch (e) {
      print('Erro ao obter modelos: $e');
      return [];
    }
  }

  Future<List<Impressao>> obterImpressoes() async {
    try {
      // TODO: Implementar chamada à API
      return [];
    } catch (e) {
      print('Erro ao obter impressões: $e');
      return [];
    }
  }

  Future<List<Alerta>> obterAlertas() async {
    try {
      // TODO: Implementar chamada à API
      return [];
    } catch (e) {
      print('Erro ao obter alertas: $e');
      return [];
    }
  }
}

// ============================================================================
// BLOC/PROVIDER
// ============================================================================

class AppProvider with ChangeNotifier {
  final ApiService apiService = ApiService();

  List<Modelo> modelos = [];
  List<Impressao> impressoes = [];
  List<Alerta> alertas = [];

  bool isLoading = false;
  String? erro;

  Future<void> carregarModelos() async {
    isLoading = true;
    notifyListeners();

    try {
      modelos = await apiService.obterModelos();
      erro = null;
    } catch (e) {
      erro = e.toString();
    }

    isLoading = false;
    notifyListeners();
  }

  Future<void> carregarImpressoes() async {
    isLoading = true;
    notifyListeners();

    try {
      impressoes = await apiService.obterImpressoes();
      erro = null;
    } catch (e) {
      erro = e.toString();
    }

    isLoading = false;
    notifyListeners();
  }

  Future<void> carregarAlertas() async {
    try {
      alertas = await apiService.obterAlertas();
      notifyListeners();
    } catch (e) {
      print('Erro ao carregar alertas: $e');
    }
  }
}

// ============================================================================
// MAIN APP
// ============================================================================

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AppProvider()),
      ],
      child: MaterialApp(
        title: 'Impressão 3D',
        theme: ThemeData(
          useMaterial3: true,
          colorScheme: ColorScheme.fromSeed(
            seedColor: Colors.blue,
            brightness: Brightness.dark,
          ),
          fontFamily: 'Roboto',
        ),
        home: const LoginScreen(),
      ),
    );
  }
}

// ============================================================================
// SCREENS
// ============================================================================

class LoginScreen extends StatefulWidget {
  const LoginScreen({Key? key}) : super(key: key);

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final usernameController = TextEditingController();
  final passwordController = TextEditingController();
  bool isLoading = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SingleChildScrollView(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              SizedBox(height: MediaQuery.of(context).size.height * 0.1),

              // Logo
              Icon(
                Icons.print_sharp,
                size: 80,
                color: Colors.blue,
              ),

              const SizedBox(height: 20),

              Text(
                'Sistema de Impressão 3D',
                style: Theme.of(context).textTheme.headlineSmall,
              ),

              const SizedBox(height: 40),

              // Username
              TextField(
                controller: usernameController,
                decoration: InputDecoration(
                  labelText: 'Usuário',
                  prefixIcon: const Icon(Icons.person),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
              ),

              const SizedBox(height: 16),

              // Password
              TextField(
                controller: passwordController,
                obscureText: true,
                decoration: InputDecoration(
                  labelText: 'Senha',
                  prefixIcon: const Icon(Icons.lock),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
              ),

              const SizedBox(height: 32),

              // Login Button
              SizedBox(
                width: double.infinity,
                height: 48,
                child: ElevatedButton(
                  onPressed: isLoading ? null : () => _login(),
                  child: isLoading
                      ? const SizedBox(
                          height: 24,
                          width: 24,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Text('Login'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _login() async {
    setState(() => isLoading = true);

    bool sucesso = await context.read<AppProvider>().apiService.login(
      usernameController.text,
      passwordController.text,
    );

    setState(() => isLoading = false);

    if (sucesso && mounted) {
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => const HomeScreen()),
      );
    }
  }

  @override
  void dispose() {
    usernameController.dispose();
    passwordController.dispose();
    super.dispose();
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({Key? key}) : super(key: key);

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _selectedIndex = 0;

  @override
  void initState() {
    super.initState();
    _carregarDados();
  }

  void _carregarDados() {
    final provider = context.read<AppProvider>();
    provider.carregarModelos();
    provider.carregarImpressoes();
    provider.carregarAlertas();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Impressão 3D'),
        elevation: 0,
      ),
      body: IndexedStack(
        index: _selectedIndex,
        children: const [
          DashboardTab(),
          ModelosTab(),
          ImpressoesTab(),
          AlertasTab(),
          ConfiguracaoTab(),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _selectedIndex,
        onDestinationSelected: (int index) {
          setState(() => _selectedIndex = index);
        },
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.dashboard),
            label: 'Dashboard',
          ),
          NavigationDestination(
            icon: Icon(Icons.layers),
            label: 'Modelos',
          ),
          NavigationDestination(
            icon: Icon(Icons.print),
            label: 'Impressões',
          ),
          NavigationDestination(
            icon: Icon(Icons.notifications),
            label: 'Alertas',
          ),
          NavigationDestination(
            icon: Icon(Icons.settings),
            label: 'Config',
          ),
        ],
      ),
    );
  }
}

class DashboardTab extends StatelessWidget {
  const DashboardTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Consumer<AppProvider>(
      builder: (context, provider, _) {
        return SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Dashboard',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 20),

              // Estatísticas
              GridView.count(
                crossAxisCount: 2,
                mainAxisSpacing: 16,
                crossAxisSpacing: 16,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                children: [
                  _buildStatCard(
                    'Modelos',
                    provider.modelos.length.toString(),
                    Icons.layers,
                    Colors.blue,
                  ),
                  _buildStatCard(
                    'Impressões',
                    provider.impressoes.length.toString(),
                    Icons.print,
                    Colors.green,
                  ),
                  _buildStatCard(
                    'Alertas',
                    provider.alertas.length.toString(),
                    Icons.notifications,
                    Colors.orange,
                  ),
                  _buildStatCard(
                    'Status',
                    'Online',
                    Icons.cloud_done,
                    Colors.cyan,
                  ),
                ],
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildStatCard(String title, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, size: 32, color: color),
            const SizedBox(height: 8),
            Text(
              title,
              style: const TextStyle(fontSize: 12, color: Colors.grey),
            ),
            const SizedBox(height: 4),
            Text(
              value,
              style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
          ],
        ),
      ),
    );
  }
}

class ModelosTab extends StatelessWidget {
  const ModelosTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Consumer<AppProvider>(
      builder: (context, provider, _) {
        if (provider.isLoading) {
          return const Center(child: CircularProgressIndicator());
        }

        if (provider.modelos.isEmpty) {
          return const Center(child: Text('Nenhum modelo'));
        }

        return ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: provider.modelos.length,
          itemBuilder: (context, index) {
            final modelo = provider.modelos[index];
            return Card(
              child: ListTile(
                leading: Icon(
                  _getIconoTipo(modelo.tipo),
                  color: Colors.blue,
                ),
                title: Text(modelo.nome),
                subtitle: Text('${modelo.tipo} • ${modelo.tamanhoMb.toStringAsFixed(2)} MB'),
                trailing: const Icon(Icons.arrow_forward),
                onTap: () {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text('Modelo: ${modelo.nome}')),
                  );
                },
              ),
            );
          },
        );
      },
    );
  }

  IconData _getIconoTipo(String tipo) {
    switch (tipo) {
      case 'engrenagem':
        return Icons.settings;
      case 'texto':
        return Icons.text_fields;
      case 'relevo':
        return Icons.layers;
      default:
        return Icons.layers;
    }
  }
}

class ImpressoesTab extends StatelessWidget {
  const ImpressoesTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Consumer<AppProvider>(
      builder: (context, provider, _) {
        return ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: provider.impressoes.length,
          itemBuilder: (context, index) {
            final impressao = provider.impressoes[index];
            return Card(
              child: ListTile(
                leading: _buildStatusIcon(impressao.status),
                title: Text('Impressão #${impressao.id}'),
                subtitle: Text('${impressao.material ?? 'N/A'} • ${impressao.status}'),
                trailing: impressao.tempoHoras != null
                    ? Text('${impressao.tempoHoras!.toStringAsFixed(1)}h')
                    : null,
              ),
            );
          },
        );
      },
    );
  }

  Widget _buildStatusIcon(String status) {
    IconData icon;
    Color color;

    switch (status) {
      case 'concluida':
        icon = Icons.check_circle;
        color = Colors.green;
        break;
      case 'em_progresso':
        icon = Icons.hourglass_bottom;
        color = Colors.blue;
        break;
      case 'falhou':
        icon = Icons.error;
        color = Colors.red;
        break;
      default:
        icon = Icons.help;
        color = Colors.grey;
    }

    return Icon(icon, color: color);
  }
}

class AlertasTab extends StatelessWidget {
  const AlertasTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Consumer<AppProvider>(
      builder: (context, provider, _) {
        if (provider.alertas.isEmpty) {
          return const Center(child: Text('Sem alertas'));
        }

        return ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: provider.alertas.length,
          itemBuilder: (context, index) {
            final alerta = provider.alertas[index];
            return Card(
              child: ListTile(
                leading: _buildAlertIcon(alerta.severidade),
                title: Text(alerta.mensagem),
                subtitle: Text(alerta.tipo),
                trailing: Text(
                  alerta.severidade.toUpperCase(),
                  style: const TextStyle(fontSize: 10),
                ),
              ),
            );
          },
        );
      },
    );
  }

  Widget _buildAlertIcon(String severidade) {
    IconData icon;
    Color color;

    switch (severidade) {
      case 'critica':
        icon = Icons.error;
        color = Colors.red;
        break;
      case 'alta':
        icon = Icons.warning;
        color = Colors.orange;
        break;
      case 'media':
        icon = Icons.info;
        color = Colors.yellow;
        break;
      default:
        icon = Icons.check;
        color = Colors.green;
    }

    return Icon(icon, color: color);
  }
}

class ConfiguracaoTab extends StatelessWidget {
  const ConfiguracaoTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        ListTile(
          title: const Text('Versão'),
          subtitle: const Text('1.0.0'),
          leading: const Icon(Icons.info),
        ),
        const Divider(),
        ListTile(
          title: const Text('Logout'),
          leading: const Icon(Icons.logout),
          onTap: () {
            Navigator.of(context).pushReplacement(
              MaterialPageRoute(builder: (_) => const LoginScreen()),
            );
          },
        ),
      ],
    );
  }
}
