import wx

# --- LÓGICA DE REDES (Clase de Negocio) ---
class CalculadoraRed:
    """Clase que maneja la lógica de direccionamiento IPv4."""
    
    def validar_ip(self, ip):
        partes = ip.split('.')
        if len(partes) != 4: return False
        try:
            return all(0 <= int(p) <= 255 for p in partes)
        except ValueError:
            return False

    def calcular_datos(self, ip, mascara):
        # Convertir IP y Máscara a binario para lógica de bits
        ip_parts = [int(p) for p in ip.split('.')]
        
        # Calcular máscara según el CIDR
        mask_bin = (0xFFFFFFFF << (32 - mascara)) & 0xFFFFFFFF
        mask_parts = [(mask_bin >> i) & 0xFF for i in (24, 16, 8, 0)]
        
        # Calcular Red (AND lógico)
        net_parts = [ip_parts[i] & mask_parts[i] for i in range(4)]
        
        # Calcular Broadcast (OR con el complemento de la máscara)
        inv_mask = ~mask_bin & 0xFFFFFFFF
        broad_parts = [(net_parts[0] | (inv_mask >> 24) & 0xFF),
                       (net_parts[1] | (inv_mask >> 16) & 0xFF),
                       (net_parts[2] | (inv_mask >> 8) & 0xFF),
                       (net_parts[3] | (inv_mask >> 0) & 0xFF)]
        
        hosts = (2**(32 - mascara)) - 2
        
        return {
            "red": ".".join(map(str, net_parts)),
            "mascara": ".".join(map(str, mask_parts)),
            "broadcast": ".".join(map(str, broad_parts)),
            "hosts": max(0, hosts)
        }

# --- INTERFAZ GRÁFICA (Clase de Vista) ---
class VentanaRedes(wx.Frame):
    def __init__(self):
        super().__init__(parent=None, title='Calculadora de Subredes IPv4', size=(450, 350))
        self.calc = CalculadoraRed()
        self.configurar_ui()
        self.Show()

    def configurar_ui(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # Entradas
        self.txt_ip = wx.TextCtrl(panel, value="192.168.1.1")
        self.spn_mask = wx.SpinCtrl(panel, min=1, max=30, initial=24)
        btn_calc = wx.Button(panel, label="Calcular Subred")
        
        # Resultados
        self.res_area = wx.StaticText(panel, label="Resultados aparecerán aquí...")
        
        btn_calc.Bind(wx.EVT_BUTTON, self.al_calcular)

        # Layout
        vbox.Add(wx.StaticText(panel, label="Dirección IPv4:"), 0, wx.ALL, 5)
        vbox.Add(self.txt_ip, 0, wx.EXPAND | wx.ALL, 5)
        vbox.Add(wx.StaticText(panel, label="Máscara (CIDR):"), 0, wx.ALL, 5)
        vbox.Add(self.spn_mask, 0, wx.ALL, 5)
        vbox.Add(btn_calc, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        vbox.Add(self.res_area, 1, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(vbox)

    def al_calcular(self, event):
        ip = self.txt_ip.GetValue()
        if not self.calc.validar_ip(ip):
            wx.MessageBox("Dirección IP inválida", "Error", wx.OK | wx.ICON_ERROR)
            return

        datos = self.calc.calcular_datos(ip, self.spn_mask.GetValue())
        
        res = (f"Dirección de Red: {datos['red']}\n"
               f"Máscara de Subred: {datos['mascara']}\n"
               f"Dirección de Broadcast: {datos['broadcast']}\n"
               f"Hosts utilizables: {datos['hosts']}")
        
        self.res_area.SetLabel(res)

if __name__ == '__main__':
    app = wx.App()
    VentanaRedes()
    app.MainLoop()
