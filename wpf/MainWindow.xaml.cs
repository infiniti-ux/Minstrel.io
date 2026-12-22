using System.Collections.ObjectModel;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;

namespace MinstrelIo;

public partial class MainWindow : Window
{
    private sealed class Challenge
    {
        public string Name { get; init; } = string.Empty;
        public string Category { get; init; } = string.Empty;
        public string Difficulty { get; init; } = string.Empty;
        public string Description { get; init; } = string.Empty;
    }

    private readonly ObservableCollection<Challenge> _challenges = new()
    {
        new() { Name = "Ivory Study", Category = "WEB", Difficulty = "MEDIUM", Description = "Sample content for interface evaluation." },
        new() { Name = "Golden Hour", Category = "CRYPTO", Difficulty = "EASY", Description = "Sample content for interface evaluation." },
        new() { Name = "Blue Period", Category = "PWN", Difficulty = "HARD", Description = "Sample content for interface evaluation." },
        new() { Name = "Line and Form", Category = "REV", Difficulty = "MEDIUM", Description = "Sample content for interface evaluation." },
        new() { Name = "Quiet Morning", Category = "FORENSICS", Difficulty = "MEDIUM", Description = "Sample content for interface evaluation." },
        new() { Name = "Starry Field", Category = "OSINT", Difficulty = "EASY", Description = "Sample content for interface evaluation." }
    };

    private string _currentPage = "Overview";
    private bool _isFullscreen;
    private WindowStyle _savedStyle = WindowStyle.SingleBorderWindow;
    private ResizeMode _savedResizeMode = ResizeMode.CanResize;
    private WindowState _savedState = WindowState.Normal;
    private double _savedLeft;
    private double _savedTop;
    private double _savedWidth;
    private double _savedHeight;

    public MainWindow()
    {
        InitializeComponent();
        ChallengeGrid.ItemsSource = _challenges;
        UpdateDetail(null);
        UpdateNavigation();
        UpdateResolution();
        UpdateFullscreenUI();
        FilterChallenges();
    }

    private void Window_Loaded(object sender, RoutedEventArgs e)
    {
        var workArea = SystemParameters.WorkArea;
        if (Width > workArea.Width - 40 || Height > workArea.Height - 40)
        {
            Width = Math.Min(Width, workArea.Width - 40);
            Height = Math.Min(Height, workArea.Height - 40);
        }
        Left = workArea.Left + (workArea.Width - Width) / 2;
        Top = workArea.Top + (workArea.Height - Height) / 2;
        UpdateResolution();
    }

    private void NavigateClick(object sender, RoutedEventArgs e)
    {
        if (sender is Button button && button.Tag is string page)
        {
            ShowPage(page);
        }
    }

    private FrameworkElement GetPage(string page) => page switch
    {
        "Solver" => SolverPage,
        "Settings" => SettingsPage,
        _ => OverviewPage
    };

    private void ShowPage(string page)
    {
        if (page == _currentPage)
        {
            return;
        }

        var previous = GetPage(_currentPage);
        var next = GetPage(page);
        previous.Visibility = Visibility.Collapsed;
        next.Visibility = Visibility.Visible;
        next.Opacity = 0;
        next.RenderTransform = new TranslateTransform(18, 0);
        next.RenderTransformOrigin = new Point(0.5, 0.5);

        var storyboard = new Storyboard();
        var fade = new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(220))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
        };
        Storyboard.SetTargetProperty(fade, new PropertyPath("Opacity"));
        storyboard.Children.Add(fade);

        var slide = new DoubleAnimation(18, 0, TimeSpan.FromMilliseconds(220))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
        };
        Storyboard.SetTargetProperty(slide, new PropertyPath("(UIElement.RenderTransform).(TranslateTransform.X)"));
        storyboard.Children.Add(slide);
        storyboard.Begin(next, true);

        _currentPage = page;
        Title = $"Minstrel.io - {page}";
        UpdateNavigation();
        if (page == "Solver")
        {
            FilterChallenges();
        }
        if (page == "Settings")
        {
            UpdateResolution();
        }
        StatusText.Text = $"{page} opened";
    }

    private void UpdateNavigation()
    {
        var active = (Brush)FindResource("GoldSoftBrush");
        OverviewNav.Background = _currentPage == "Overview" ? active : Brushes.Transparent;
        SolverNav.Background = _currentPage == "Solver" ? active : Brushes.Transparent;
        SettingsNav.Background = _currentPage == "Settings" ? active : Brushes.Transparent;
        OverviewNav.FontWeight = _currentPage == "Overview" ? FontWeights.Bold : FontWeights.Normal;
        SolverNav.FontWeight = _currentPage == "Solver" ? FontWeights.Bold : FontWeights.Normal;
        SettingsNav.FontWeight = _currentPage == "Settings" ? FontWeights.Bold : FontWeights.Normal;
    }

    private void SearchChanged(object sender, TextChangedEventArgs e) => FilterChallenges();

    private void CategoryChanged(object sender, SelectionChangedEventArgs e) => FilterChallenges();

    private void FilterChallenges()
    {
        if (ChallengeGrid == null || SearchBox == null || CategoryFilter == null)
        {
            return;
        }

        var query = SearchBox.Text.Trim();
        var category = (CategoryFilter.SelectedItem as ComboBoxItem)?.Tag?.ToString() ?? "ALL";
        var filtered = _challenges
            .Where(item => (category == "ALL" || item.Category == category)
                && (query.Length == 0 || item.Name.Contains(query, StringComparison.OrdinalIgnoreCase) || item.Category.Contains(query, StringComparison.OrdinalIgnoreCase)))
            .ToList();

        ChallengeGrid.ItemsSource = filtered;
        ResultCount.Text = $"{filtered.Count} item{(filtered.Count == 1 ? string.Empty : "s")}";
        if (filtered.Count > 0)
        {
            ChallengeGrid.SelectedItem = filtered[0];
        }
        else
        {
            UpdateDetail(null);
        }
    }

    private void ChallengeSelected(object sender, SelectionChangedEventArgs e)
    {
        UpdateDetail(ChallengeGrid.SelectedItem as Challenge);
    }

    private void UpdateDetail(Challenge? challenge)
    {
        DetailName.Text = challenge?.Name ?? "No item selected";
        DetailMeta.Text = challenge == null ? string.Empty : $"{challenge.Category}   {challenge.Difficulty}";
        DetailDescription.Text = challenge?.Description ?? "Try another category or clear the search field.";
    }

    private void PresetClick(object sender, RoutedEventArgs e)
    {
        if (sender is not Button button || button.Tag?.ToString() is not string tag)
        {
            return;
        }
        var parts = tag.Split('x');
        if (parts.Length == 2 && int.TryParse(parts[0], out var width) && int.TryParse(parts[1], out var height))
        {
            ResizeWindow(width, height);
        }
    }

    private void ApplySizeClick(object sender, RoutedEventArgs e)
    {
        if (int.TryParse(WidthBox.Text, out var width) && int.TryParse(HeightBox.Text, out var height))
        {
            ResizeWindow(width, height);
        }
        else
        {
            StatusText.Text = "Enter a valid width and height";
        }
    }

    private void ResizeWindow(int width, int height)
    {
        if (width < 1100 || height < 700)
        {
            StatusText.Text = "Minimum window size: 1100 x 700";
            return;
        }
        Width = width;
        Height = height;
        StatusText.Text = $"Window size: {width} x {height}";
        UpdateResolution();
    }

    private void UseScreenSizeClick(object sender, RoutedEventArgs e)
    {
        ResizeWindow((int)SystemParameters.PrimaryScreenWidth, (int)SystemParameters.PrimaryScreenHeight);
    }

    private void FullscreenClick(object sender, RoutedEventArgs e) => ToggleFullscreen();

    private void Window_KeyDown(object sender, KeyEventArgs e)
    {
        if (e.Key == Key.F11)
        {
            e.Handled = true;
            ToggleFullscreen();
        }
        else if (e.Key == Key.Escape && _isFullscreen)
        {
            e.Handled = true;
            ToggleFullscreen();
        }
    }

    private void ToggleFullscreen()
    {
        if (!_isFullscreen)
        {
            _savedStyle = WindowStyle;
            _savedResizeMode = ResizeMode;
            _savedState = WindowState;
            _savedLeft = Left;
            _savedTop = Top;
            _savedWidth = Width;
            _savedHeight = Height;

            WindowState = WindowState.Normal;
            WindowStyle = WindowStyle.None;
            ResizeMode = ResizeMode.NoResize;
            Left = 0;
            Top = 0;
            Width = SystemParameters.PrimaryScreenWidth;
            Height = SystemParameters.PrimaryScreenHeight;
            Topmost = true;
            _isFullscreen = true;
            StatusText.Text = "Fullscreen enabled";
        }
        else
        {
            _isFullscreen = false;
            Topmost = false;
            WindowStyle = _savedStyle;
            ResizeMode = _savedResizeMode;
            Left = _savedLeft;
            Top = _savedTop;
            Width = _savedWidth;
            Height = _savedHeight;
            WindowState = _savedState;
            StatusText.Text = "Windowed mode";
        }
        UpdateFullscreenUI();
        UpdateResolution();
    }

    private void UpdateFullscreenUI()
    {
        var label = _isFullscreen ? "Exit fullscreen" : "Fullscreen";
        FullscreenButton.Content = label;
        SettingsFullscreenButton.Content = _isFullscreen ? "Exit fullscreen" : "Enter fullscreen";
    }

    private void UpdateResolution()
    {
        CurrentResolution.Text = $"{Width:0} x {Height:0}";
        if (!WidthBox.IsFocused)
        {
            WidthBox.Text = $"{Width:0}";
        }
        if (!HeightBox.IsFocused)
        {
            HeightBox.Text = $"{Height:0}";
        }
    }
}
